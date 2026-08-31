# AUDIT RECORD — THE LEDGER AS AN INSTRUMENT (2026-09-01)

**READ-ONLY AUDIT. NOTHING WAS CURED, NOTHING WAS BUILT, NO SOURCE FILE WAS
EDITED.** `main` at `bd42c28`, tree clean (`git status --porcelain` → 0 lines),
zero open PRs (`gh pr list --state open` → empty). This file is the only thing
written.

**THE HEADLINE: of the twenty-one items relayed to this audit as open work, four
are real, open and correctly stated; three are real but mis-priced or
mis-scoped; seven are real and ALREADY SETTLED; five are FALSE AS STATED; and two
are PHANTOMS with zero occurrences in the tree.** **Seventeen of twenty-one carry
a material error.** The two cheapest genuine defects I found are not on the
ledger at all, and two of the relayed items turn out to be **adjacent entries of
a single printed dictionary**, harvested and re-attached to unrelated symbols.

---

## HYGIENE

`SPINE_TEST_WORKER=128` on every drive, never unset, never another number.
**`statespec_shards.run_shard()` was never called.** No container was created;
no container was touched; **`spine-the62` was never named to any command.** Every
drive ran `python3 -B` with `PYTHONDONTWRITEBYTECODE=1`; every scratch file lives
outside the repo. `.env`/`.envrc` were never opened, and no key or matched value
is printed here. All digests below are **HEX**. `test_fictional_register`
baselined green before this file was written — `Ran 7 tests … OK`, exit 0 — and
was re-run over this file at the end.

---

## THE ENUMERATION RULE — DERIVED, NOT TAKEN FROM THE BRIEF

I looked for how this repository actually marks something as owed. **It has
exactly one machine-checkable marker and one prose convention, and they are not
the same ledger.**

**(A) MACHINE-CHECKABLE — the checkbox docket.** `fix_plan.md`'s header declares
the rule itself at line 17: *"Now (top unchecked item = next pass's work)"*, and
line 5: *"checked items are pruned once their proof is in the record."* So an
unchecked box is owed work by the file's own definition.

```
grep -cE '^\s*- \[ \]' fix_plan.md   → 48
grep -cE '^\s*- \[[xX]\]' fix_plan.md → 20
```

**48 items.** All 48 sit inside the `## Now` span (lines 17–12757); the `##
Queue`, `## Flags` and `## Failures` sections return **0**.

**(B) PROSE — the append-only banner tail.** Each landed lane publishes a block
headed `FINDINGS … OPEN AT LANDING`, plus lines marked `OWED` / `STILL OWED` /
`STILL UNMEASURED` / `NAMED NOT CARRIED` / `NOT CURED`.

```
grep -nE 'FINDINGS.{0,40}(OPEN|LANDING)' fix_plan.md → 17154, 17256, 17364
```

Enumerating the five banners in the tail (separators at 17073 / 17125 / 17209 /
17293 / 17391) returns **24 designations, of which 3 are superseded later in the
same file** — leaving **21 live**.

**THE RULE MUST CARRY A SUPERSESSION CLAUSE, AND THAT IS ITSELF A FINDING.**
`fix_plan.md:17154` heads two items *"FINDINGS STILL OPEN AT LANDING"* — **F61**
and **F62** — and both are closed **146 lines below**, at `:17300` (*"F62 …
CLOSED WITH A FLOOR"*) and `:17307` (*"F61 … DELETED RATHER THAN CORRECTED"*).
**The open claim carries no forward pointer to its own closure.** A reader who
greps the marker and reads the first hit collects two dead items.

**Rule returns: 48 + 21 = 69 live items at `bd42c28`.**
**Overlap with the sixteen relayed to me: FOUR.** Twelve of the sixteen are
relayed from records the current ledger no longer carries.

---

## THE TABLE — most actionable first

Verdict key: **OPEN** = real and owed · **SETTLED** = real, already driven /
cured / refused on the record · **FALSE** = literally true or partly true, but
false as stated · **PHANTOM** = does not exist.

| # | item | verdict | EXISTS | TRUE AS STATED | ALREADY SETTLED | SEVERITY · (a) silence=success? (b) un-re-derivable number? |
|---|---|---|---|---|---|---|
| 1 | **MEDIUM-1's two `_CLOSES` rows** | **OPEN** | YES — `test_fictional_register.py:376`, **13 rows**; no `match`/`case` row, max probe depth **1** | **TRUE, driven twice independently.** Strip the `cases` arm → **0 of 13 red**. Cap recursion at depth 1 → **0 of 13 red**. Controls bite: strip `handlers` → 1 red; strip descent entirely → 4 red | **NO.** `door-the-guard-layer-derive-six-2026-08-30.md:32-55`; `fix_plan.md:17106` *"Owed deliberately, not overlooked … Two rows close it."* File untouched since `ef5c919` | **MEDIUM.** **(a) YES — the purest case in the ledger.** (b) no number |
| 2 | **`check_census.py`'s 98 vs 99** | **OPEN** | YES — `crucible/check_census.py:938` *"Of the 98…"* vs `:961` *"…in the 99…"*, same population, 23 lines apart | **TRUE** — both shas derive **98**; `99` is the wrong one. Present in flat prose, not a wrap artefact | **NO** — reported `door-the-census-tooth-cure-twelve` at then-lines 939/962; never cured | **MINOR.** One-character edit. (a) NO (b) NO. **Not on any ledger** |
| 3 | **founder-docket header count** | **OPEN** | YES — `exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md:3` *"Eleven questions in five rounds"* | **FALSE and stale**: `grep -c '^### Q'` → **14**; `grep -c '^## ROUND'` → **8** (rounds 6–8 landed 08-31 / 09-01) | **NO** | **MINOR.** `BUILD_AUTHORED, NOT CANON` — a maker may fix it. **(b) YES — a stale count on the founder's own desk.** Not on any ledger |
| 4 | **`console_api.py`'s three un-retired posture sentences** | **OPEN** | YES — `:20-22`, `:224-226`, `:580-582`; file byte-identical to `4f4da5e` | **TRUE.** All three present-tense; all three false: `console_card_ledger` at `:841-844` carries `operator: WitnessedOperator = Depends(require_operator)` and one sentence says the aggregates *"stay that way"* | **NO.** `door-h3-reporter-shield-2026-08-27.md:14` retired the claim in four *other* files; these three were found after and never cured | **LOW.** Prose only — no guard, no behaviour, no reach claim. (a) NO (b) NO |
| 5 | **the binding-form walker (five spellings)** | **OPEN, price FALSE** | YES — `test_fictional_register.py:580` `isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign))`, exact; all five forms unhandled (they appear only in the docstring, `:507-513`) | **HOLE TRUE, PRICE FALSE.** `217` re-derives exactly. **`"17 instances across 212 files, four of the five"` does not**: re-derived at module scope — the only scope the sentence's own header admits — it is **3 instances, 2 files, 2 of the 5 forms**. The `NamedExpr` 13 are all inside function bodies. Anywhere-in-file it is a different number again (For 1,197 · withitem 1,859 · Global 7 · NamedExpr 13 · MatchAs 0) | **NO** — open, priced, disclosed in the shipped docstring | **MEDIUM** for the hole. **(a) YES.** **(b) YES — the price is scope-mixed and re-derives to nothing.** The banner at `fix_plan.md:17089` ships it verbatim |
| 6 | **the owed withdrawal of *"DRIVEN CLOSED"*** | **OPEN** | YES — the false claim stands at `door-the-reason-guard-fail-closed-2026-08-31.md:311` (*"R5real's own ceiling — NAMED, and DRIVEN CLOSED"*) | **TRUE.** `door-the-reason-guard-the-removal-2026-08-31.md:341-342` — `path.scope.getBinding` returns a binding for an **import**, so binding⇒shadowed reds **28 of 28** honest references (`kind: module`) | **NO.** Named as owed at `:478`; records are SEALED, so only a new record can withdraw it. No later record does | **MEDIUM.** **(a) YES** — a reader takes *"DRIVEN CLOSED"* as evidence it was driven. Not a maker job: a record act |
| 7 | **F69 — the founder sentence's commit count** | **OPEN, cure FALSE** | YES — `crucible/check_census.py:377-378` | **The defect is TRUE; the ledger's REPLACEMENT is already stale.** `fix_plan.md:17383` prescribes *"one distinct blob, two commits, one on `main`"*. At `bd42c28`: **2 distinct blobs, 4 commits, 2 on `main`** | proposed `door-…-fourteen:142`; **not applied** | **MINOR.** **(b) YES — and the ledger's cure would mint a fresh instance of the F61 species it convicted.** Correct remedy: write no count |
| 8 | **D-078 at a named sha** | **OPEN — FOUNDER ONLY** | YES — `DECISIONS.md:4295`; `cfaf88c` resolves (`git cat-file -t` → commit) | **TRUE and UNDERSTATED** — the row is **two acts** behind, not one. `evals/check_pins.py` today hashes `9d6764ac…`; D-078's span carries `fc30223b`/`e89d9400`/`e95023b3`/`33a4649b` and neither missed act | **NO.** Refused to the machine BY NAME: `fix_plan.md:16556` — *"his act, not this hand's"* | **P2.** (a) **YES for D-078 itself** — nothing compares it to the tree. (b) NO — every value re-derives with `shasum` |
| 9 | **the master re-mirror** | **OPEN — FOUNDER ONLY** | YES — named live at `fix_plan.md:16694` | **TRUE, driven.** Master still prints `a9a1127f…`, zero `631793ab…`. Lag = **exactly one re-seal**, matching the traveler's own corrected row (the road-walk audit had called it two) | **NO.** Master untouched since `d688272` | **P2.** **(a) YES — the master side is witnessed by nothing;** `test_section22_seal.py` never compares it, so the drift survives a green CI indefinitely |
| 10 | **the vault amendment** | **OPEN — UNASSIGNABLE** | YES — `sheets/ROAD_WALK_HANDOFF_2026-08-29.md:230`; `fix_plan.md:16506` | **TRUE.** Law 1's own word is *"ever"*; the machine refused and said why | **NO.** Absent from `exchange/` and from every 08-30 → 09-01 record | **P2. Assigning this to a maker IS the violation it names.** (a) n/a (b) n/a |
*(rows 11 onward are the non-actionable tail — every one is settled, false, or absent. The ordering requirement is satisfied by rows 1–10.)*

| 11 | **F71 — `flat_prose` blind across implicit string concatenation** | **SETTLED** | YES — `crucible/check_census.py:2330` (`def flat_prose`), return at `:2363`; it strips `#:`, `*` and backticks and **does not strip quote characters** | **TRUE, and all four numbers re-derive EXACTLY at `bd42c28`: 145 boundaries · 68 inside `say(...)` · 67 mid-sentence · 66 unfindable.** The door's worked example at `:3805-3806` reproduces character for character. Method note: the count is *plain* STRING tokens only — including f-string sides gives 273/83 instead | **YES — driven, doored, graded, and carried by name.** `door-the-census-tooth-cure-fourteen-2026-09-01.md:418` (CHARGE FOUR), `:443-451` (the ruling), `:453-458` (F71 · MINOR), `:658`; maker side `maker-…-fourteen:400-412`. In `fix_plan.md:17364` | **MINOR, disclosed ceiling.** **(a) YES — that is the finding, and it is why it was carried.** **(b) NO — fully re-derivable; I did it.** The file is byte-identical to the measured artifact (`583f611d…`). **Zero drift. The orchestrator's belief is CORRECT — do not brief a maker** |
| 12 | **`walk.py:128` returns no `claims`** | **SETTLED** | YES — three value-returns in `understand_and_route`: `:84` and `:95` carry `claims`; **`:128` does not** | **LITERALLY TRUE, MATERIALLY BOUNDED — and it has never run.** `landed` is set only after `BUDGETS["card_landing_seconds"] = 4.5`; measured on **both** sealed paid runs, **zero** `continue` rows under 4.5 s (`the-62-final`: 19 rows, min 20.6 s; `the-47-split`: 35 rows, min 16.5 s). Only `run_tranche.py:517` reads `claims`; `worker.py:537` never does; **adding the key would red zero tests** | **YES, TWICE, EXPLICITLY.** `maker-the-dormant-abstention-loop-2026-09-01.md:314` — *"CONFIRMED, CARRIED NOT CHASED — and it is the FULL-SUCCESS path… Not chased, per instruction."* `door-the-dormant-fields-2026-09-01.md:397-407`, and again at `:657-660` under **EVERY CLAIM I COULD NOT FULLY DERIVE** | **MINOR / latent.** (a) mostly NO — 155 of 176 cases red and the run halts on the first of 37 emergency cases — **but there is a real 21-case silent band** (all `pk2.*`, made of 50 absent-sentinels + 7 empty lists, where `compare()` is satisfied *by the claim's absence*). (b) no number. **Briefing it as an undiscovered defect would say something false** |
| 13 | **`contracts::isdigit`'s 80 · `criteria/people`'s 27** | **FALSE + PHANTOM — and they are the SAME number pair** | The **80** exists; the **27** exists; **neither belongs to the symbol the ledger names.** `grep -n "contracts"` over both unicode records → **nothing**. `criteria/people` appears in `redoor-d122-2026-08-24.md` only at `:45`, `:184`, `:286`, always as `criteria/people.py:392` carrying a tenant-predicate SQL string — **no count of 27 anywhere** | **FALSE.** Both are entries of **one printed dict**, and they are **adjacent lines** — `door-the-unicode-table-round-2026-08-30.md:419-421`: `('Cn','Nd'):80, ('Cn','Mn'):36,` / `('Cn','Lu'):27, …`. They are **Unicode 15.0.0→16.0.0 category-churn counts measured in the tripwire lane**, not occurrence counts and not about `contracts.py:409`. Re-derived at `bd42c28` on both interpreters: total churn **5,813**, `('Cn','Nd')` **80**, `('Cn','Lu')` **27**, `str.isdigit()` True 808 → 888, **delta exactly 80** — every cell of the record reproduces | **YES for the 80** — driven and doored 2026-08-30, and already fenced: `corpus_harness.py:1039-1053` pins that every character the lane actually holds agrees on `(isalpha, isdigit, category)` to a matching digest **on both interpreters**, so the 80 divergent code points are outside everything the lane holds | **NONE.** (a) NO (b) NO — both re-derive. **The ledger took two adjacent entries of one churn dict and attached two unrelated symbol names to them.** This is the audit's clearest specimen of relay corruption |
| 14 | **`/dev/fd/N`** | **SETTLED** | YES — driven live today: `stop_reason('.env')` returns the protected-name stop; `stop_reason(fd)` returns `''`; `_read_text(fd)` reaches the bytes; `realpath` does not resolve a file descriptor | **TRUE, and materially disclosed** — named at four sites in the artifact (`check_census.py:1959-2054`) | **YES.** Driven `door-…-six:212-241`; refuted-as-closable `door-…-seven` (M14); carried `door-…-eight/nine/eleven/twelve` as a **founder measurement, not a ruling** | **NONE for a maker.** (a) NO — loud at four sites. (b) NO — re-derived in seconds. **Driven at least four times already** |
| 15 | **`.GIT` as a walked prune** | **SETTLED — REFUSED** | YES — 22 paths under `.GIT/`, reproducing the artifact's published **22** at `check_census.py:1045` | **TRUE and priced to the digit**; the file calls its own earlier framing false | **YES — explicitly REFUSED with its reason** at `check_census.py:1084-1090`: *"curing a security hole in a speed prune is F47's convicted crime."* Graded `OPEN, DISCLOSED` in `door-…-nine:646` | **NONE.** (a) NO (b) NO |
| 16 | **F72 — the sha exemption's 120-char hole** | **SETTLED** | YES — `check_census.py:4836`, the `.{0,120}` window | **TRUE, and all four numbers re-derive EXACTLY**: 8 windows · 1,080 chars · 0.3403% of flat prose · **0** totals exempted. All eight matches are real shas | **YES** — built, bounded, measured, graded MINOR by door fourteen | **NONE.** (a) NO — the `got=` prints the list. (b) NO |
| 17 | **the census header restructuring** | **SETTLED (ruled) — but UNOWNED** | Ruling YES; a ledger entry NO — it appears in **no** census banner | **UNDERIVED as an open item** — nobody is claiming it today | **YES — TAKEN WITH TWO AMENDMENTS**, `door-…-five:709`; partially executed round ten (−95 prose lines, itemised at `maker-…-ten:321-338`) | Header has grown **925 → 1,269 lines** since the ruling. Real, unowned, off-ledger |
| 18 | **F73 — the predicate's second clause** | **SETTLED / INERT** | **No curable site** — the predicate occurs **0** times in the artifact | Literally true; **materially inert** — conditional on a restatement that has not happened | **YES** — driven and answered, `door-…-fourteen:379-405` | **NONE.** Not open work |
| 19 | **F70 — the `nothing estimated` withdrawal** | **FALSE** | Phrase absent from `check_census.py` (raw **and** flat prose) | **FALSE AS STATED.** `fix_plan.md:17385` says *"named in **no maker record**; it survives in **three sealed door records**."* It **is** named in a maker record — `maker-the-census-tooth-cure-ten-2026-08-31.md`. The door's actual finding said *"three sealed **records**"*, one of which is that maker record | door fourteen graded it MINOR | **(b) YES — and the miscount is `fix_plan.md`'s own, introduced while transcribing its source.** Nothing is curable in the artifact |
| 20 | **fix_plan's F9 mis-attribution** | **FALSE — wrong document, and the real one is cured** | Two `F9 (P2)` banners exist (`fix_plan.md:4784` and `:6878`); neither concerns attribution | **FALSE.** `:4784` is about **stale citations**, and everything it cites resolves — both migrations exist and the guard it claims to build is live at `test_migrations.py:1432` | **YES.** The real "F9 mis-attribution" is `door-the-loop-closes-2026-08-30.md:63`, and it is **CURED at `bd42c28`**: `test_console_holds.py:72` carries the strike-and-replace, ~~*"unreachable BY CONSTRUCTION (0003's `resolved_requires_verified`)"*~~ → *"unreachable because nothing advances the axes it needs"* | **NONE. This is last round's failure mode exactly: a true finding relayed against the wrong document, after it was cured.** |
| 21 | **Gate A's three migrate-path rulings** | **FALSE** | *"migrate path" / "migrate-path" / "migrate_path"* → **zero** hits in any `.md` | **FALSE, materially.** There are **no rulings.** There is one **unruled** seam (`.github/workflows/deploy-gate-a.yml:98-99` refuses by name until `GATE_A_MIGRATE_PATH` is set), two `sheets/GATE_A_REVIEW_SHEET.md` rows marked **OPEN**, and a separate home-shape fork. Calling them *rulings* inverts their state | **NO — pending, unheld.** Booked for **SITTING ③** (`exchange/AFTER_THE_SITTINGS_MACHINE_TRACK.md:87`) | **P2, founder-blocked, zero maker work — acting on a parked item is a campaign P0.** Carryable fact: `GATE_A_MIGRATE_PATH` is **two acts on one undecided path** (the ordered migration apply **and** the `spine_app ALTER ROLE … LOGIN PASSWORD`); ruling only the migrate job leaves the password swap with no route |
| 22 | **`reasons::has_visible_character` — "5,812 across 63 sites"** | **FALSE AS STATED — see the section below; both numbers are CORRECT** | | | | |
| 23 | **`check_pins.py::CANONICAL` — "REPORT, never move"** | **PHANTOM** | `CANONICAL` exists (`evals/check_pins.py:30`, 11 files, all present). **The ruling does not.** `grep -rn "REPORT, never move" .` → **0 hits repo-wide.** `grep -c check_pins evals/records/door-verifier-pub-2026-08-28.md` → **0** | That record's two `CANONICAL` mentions are `verifier/EXPORT_FORMAT.md`'s CANONICAL section and the verifier's CANONICAL *layer* — a different object | The only `CANONICAL`-specific ruling is **closed**: G-1's addition RATIFIED RETROACTIVELY (`CAMPAIGN_CONTRACT.md:138-142`, `DECISIONS.md:4332-4336`) | **NONE. Strike the row; do not brief a maker.** (a) NO — `check_pins.py:284/287` prints `✓ all present` or `✗ missing [...]` |
| 24 | **census MINOR: *"only a prefix spelled entirely from the mark alphabet survives"*** | **PHANTOM** | **0 occurrences.** The single raw `mark alphabet` hit at `check_census.py:4732` is a different sentence (*"the mark alphabet F54 and F55 were both graded on is untouched"*) | — | still listed as live at `fix_plan.md:17190` | **NONE. Briefing it is briefing a phantom** |
| 25 | **census MINOR: the founder ruling's *"three of the five"*** | **PHANTOM** | `grep -c "three of the five" crucible/check_census.py` → **0** | — | still listed as live at `fix_plan.md:17190` | **NONE** |

---

## THE NUMBER I WAS ASKED TO CHECK — `has_visible_character`

**BOTH NUMBERS RE-DERIVE EXACTLY AT `bd42c28`. NEITHER IS STALE. THE SENTENCE
THAT WELDS THEM IS FALSE.**

The two figures live together in one in-code disclosure,
`packages/spine/intake/damper.py:365-376`, which ends *"Named, measured, NOT
cured here: different file, separable ruling."*

**① 5,812 is a UNICODE-TABLE DIVERGENCE over code points — not occurrences.**
Driven on both interpreters present on this box:

```
python3.14  (unidata 16.0.0)   has_visible_character TRUE : 154809
python3.12  (unidata 15.0.0)   has_visible_character TRUE : 148997
TRUE@16 only 5812 · TRUE@15 only 0 · symmetric difference 5812 · 15 ⊆ 16 True
```

**Exact, to the digit, and one-directional** — as the record and the disclosure
both state.

**② 63 is a CALL-SITE count, and it is still exactly 63.** AST-counted over the
tracked `.py` set (`ast.Call` whose callee names the function):

```
AST genuine CALL nodes: 63    AST def nodes: 1
calls inside tests/: 5   outside tests/: 58   files with calls: 21
```

**63 and 58 match the record to the digit.**

**③ AND HERE IS THE FINDING.** The record's *stated method* was a grep —
*"`has_visible_character(` appears **63** times outside its own `def`"*. That
grep now returns **65**. The two extra hits are **`damper.py:370` and `:373`**,
and they are **comment lines inside the disclosure that publishes the number
63**. The commit that shipped the sentence is the commit that falsified it:

```
ef5c919 (parent)  63       ← what the record measured
9670845 (the commit that ADDED the record file)  65
… bd42c28         65
```

**The count was true for zero commits after it was written down.** The substance
survives; the method does not. Corrected form: **63 calls in 21 files, 58 of
them outside `tests/`** — and 5,812 is a **separate** measurement about code
points, not a distribution "across 63 sites". *"5,812 across 63 sites"* welds two
independent quantities into a sentence neither supports.

**Verdict: not stale — by zero. FALSE AS STATED — by conflation.**

---

## ITEMS MY RULE RETURNS THAT THE BRIEF DOES NOT LIST

Both directions are findings; these are the reverse direction.

1. **A LIVE CLOCK EXPIRES TOMORROW.** `fix_plan.md:16695` — *"sitting ③ by
   **09-02** (the stop-rule's live clock; ①② substantively discharged)."* Today
   is 09-01 and the sitting is unheld. **Surface this before anything else.**
2. **The `_CLOSES` manifest admits four arms while the walker has five.**
   `test_fictional_register.py:371-372` lists *"each of the four arms of
   `_module_scope` (`body`, `orelse`, `finalbody`, `handlers`)"* — the code at
   `:443-446` descends **five**, and the fifth, `cases`, is exactly the
   unwitnessed one. The docstring at `:430-434` claims `match`. The over-claim
   and the omission agree with each other, which is why nothing caught it.
3. **The reason guard's SEVERE, and it was not built.** *"The only version that
   is not a strict superset of (B) is (B)"* holds at conjunction scope (0
   disagreements / 744 expressions) and **fails at expression scope** — a
   genuine strict middle exists, **(A) ⊋ FIX-EXPR ⊋ (B)**. The false sentence
   stands in a sealed maker record
   (`maker-the-reason-guard-the-removal-2026-08-31.md:334`); the door's
   correction is at `door-…-the-removal:217` and `:499`. The rider preserves the
   conclusion — the middle exists in the rule, not in the choice.
4. **The banner's *"A FOURTEENTH ESCAPE, UNDISCLOSED"* is now STALE.** The
   escape is real and passes test (a) — `useCallback(() => gate, deps)` returns
   a **function, always truthy**, so the control is armed always and today's `|`
   rule greens it — but it **is** disclosed, at
   `test_reason_visible.py:597-601`, by the lane's own comment hunk. The
   liveness claim re-derives exactly: 19 grep lines = **6 imports + 13 calls**,
   confirmed at `bd42c28`.
5. **Reason-guard MINORs, verified live:** *"nothing left to be short of"*
   survives at `test_reason_visible.py:917`; the file is **1,576** lines against
   a baseline of 1,578, so the `total` column's **+1 in every row** stands.
6. **`u7.source_and_timestamp` is a DEAD DECLARATION** — `compare` returns
   `(True, None)` across a 132-pair sweep, zero non-passing; 12 of 637
   declarations are bare-null; `compare` has exactly one caller. Adjudicated in
   `door-the-dormant-fields-2026-09-01.md:409-500` with **no cure ordered**, and
   the door recorded *why* it stays lawful: contingently, because no published
   count reads field declarations. **The day a coverage row counts authored
   fields, they become an over-claim.** A standing hazard, not open work.
7. **`_reads`' local-subtraction strips are unwitnessed too** — stripping either
   the `Store`/`Del` subtraction or the function-arg subtraction leaves all 13
   `_CLOSES` rows green and the shipped file green. Same silence=success shape
   as item 1, one layer down, and **not** bought by the two rows item 1 buys.
8. **The subtraction the brief and the record chain both carry has decayed
   twice more.** `393 of 610` → the true figure at `bd42c28` is **424 of 641**.
   The banner already says why 217 was the number chosen: *"217 is stated on
   purpose, because it is the number that does not rot."* The chain kept citing
   the one that does.
9. **`assertIn("EIGHT", self.doc)` IS A GUARD WHOSE SILENCE AND SUCCESS ARE
   INDISTINGUISHABLE, AND IT IS UNCURED.** `packages/spine/tests/
   test_tranche_stop_law.py:486`. The token survives inside **"EIGHTEEN"** in
   struck-through history elsewhere in the same docstring, so the pin cannot
   tell the live count sentence from retired prose. Driven: rewriting
   *"implements EIGHT"* → *"implements NINE"* and the assertion **still
   passes**. Named as a finding in `door-the-dormant-fields-2026-09-01.md:367-
   374` (*"ITEM 4 IS SILENT, WHICH IS ITSELF A FINDING"*), never cured.
   **Cheapest cure: pin the sentence, not the word.** This is the closest
   competitor to the item I would work next.
10. **The `expect.degraded` grading fork is uncured AND unraised.**
    `corpus_harness` grades `degraded` unconditionally (`:2153`, all 179 cases
    author `[]`) while `run_tranche` gates `route` on `"route" in exp`. Parity
    would **red every case whose live wire degraded a step** — it is a
    grading-policy change, not plumbing, and it *"makes the tranche's pass rate
    a function of wire health."* `door-the-dormant-fields-2026-09-01.md:385-
    395` explicitly notes the record does not raise it. **Founder-lane.**
11. **The `contracts.py:409` the ledger mis-cites has a real open defect — and
    it is not Unicode.** `fix_plan.md:2408`: `parse_response` collapses every
    ValidationError to an anonymous `invalid_output` with `failure_kind=None`,
    so *"a validator raise would seal a LAW-refusal as a schema failure"* —
    and `_groups_are_not_people` *"carries that defect today"*. `:2415-2425`
    records the same wound on U3, unbounded, where building the arm turned
    **17 tests red across four modules** and was backed out. Live, disclosed,
    uncured. **The ledger pointed at this file and reported the wrong thing
    about it.**
12. **Three sealed records still owe dated corrections** —
    `door-tranche-2-2026-08-29.md`, `the-47-split-2026-08-28.md` and
    `the-62-final.json`, per `door-the-dormant-fields-2026-09-01.md:641-644`
    citing `door-the-strike-2026-08-30.md` F2. Unpaid.
13. **The 48-item checkbox docket is three weeks cold** — see the ruling below.

## ITEMS THE BRIEF LISTS THAT MY RULE DOES NOT RETURN

Thirteen of them. `/dev/fd/N`, `.GIT`, the census header, `isdigit`'s 80,
`criteria/people`'s 27, the three posture sentences, F9, `CANONICAL`, Gate A,
D-078, the vault amendment, the master re-mirror and `walk.py:128` appear in
**no** `FINDINGS … OPEN AT LANDING` block and in **no** unchecked box. They are
relayed from older records — which is precisely why five of them turned out to
be false as stated and two to be phantoms.

---

## THE COUNTS

Counting F69–F73 as the five items they are, the brief relayed **21**:

| class | count | which |
|---|---|---|
| **REAL, OPEN, AND CORRECTLY STATED** | **4** | MEDIUM-1's two `_CLOSES` rows · `console_api.py`'s three posture sentences · the vault amendment · the master re-mirror |
| **REAL AND OPEN, BUT MIS-STATED** | **3** | the binding-form walker (hole real, **price re-derives to nothing**) · F69 (defect real, **the ledger's prescribed cure is already stale**) · D-078 (**two acts behind, not one**) |
| **REAL BUT ALREADY SETTLED / REFUSED / DRIVEN** | **7** | `/dev/fd/N` · `.GIT` prune · the census header ruling · `walk.py:128` · F71 · F72 · F73 |
| **FALSE AS STATED** | **5** | *"5,812 across 63 sites"* · `contracts::isdigit`'s 80 · F9 · Gate A's *"three rulings"* · F70 |
| **PHANTOM — zero occurrences in the tree** | **2** | `criteria/people`'s 27 · `CANONICAL`'s *"REPORT, never move"* |

**SEVENTEEN OF TWENTY-ONE RELAYED ITEMS CARRY A MATERIAL ERROR** — already
settled, false as stated, mis-priced, mis-attributed, or absent from the tree.
**Four are real, open and safe to brief as written.**

Counted a second way, against the two campaign test questions: of the 21, exactly
**five** are guards whose SILENCE and SUCCESS are indistinguishable (the two
`_CLOSES` rows · the binding-form hole · the owed *"DRIVEN CLOSED"* withdrawal ·
the master re-mirror · F71 — the last already ruled a disclosed ceiling), and
exactly **four** are numbers nobody can re-derive as written (the binding-walker
price · F69's prescribed replacement · F70's *"three sealed door records"* · the
founder-docket header). **Every other number in the ledger that I tested
re-derived to the digit — 5,812 · 154,809 · 148,997 · 63 · 58 · 217 · 212 ·
145/68/67/66 · 8/1,080/0.34% · 80 · 27 · 22 · 5,813. The campaign's arithmetic is
sound. Its bookkeeping is not.**

---

## RULING ON THE LEDGER AS AN INSTRUMENT

**It is not one ledger. It is two, and the machine-checkable one has been dead
for three weeks.**

- The **48 unchecked boxes** — the only half a grep can find, and the half
  `fix_plan.md`'s own header calls *"next pass's work"* — carry no date newer
  than **2026-08-13**. Since that date this repository has landed **114 commits**
  and **110 dated records**, i.e. **every record in `evals/records/`
  postdates the newest date stamp in the checkbox docket.** Nothing in the live
  campaign has been checked off, checked on, or pruned.
- The **live** ledger is the append-only banner tail plus `fix_plan.md:16691-
  16695`. It is prose. It has **no marker a tool can read**, no supersession
  link, and — demonstrated at `:17154` versus `:17300`/`:17307` — **it publishes
  an item as OPEN and its closure 146 lines later with no pointer between
  them.**
- **The relay corrupts on transcription, and it is measurable.** F70's *"three
  sealed door records"* is the door's *"three sealed records"* with one word
  added that inverts the finding. F9 is a real finding attached to the wrong
  document, after that finding was cured. *"REPORT, never move"* is a quotation
  of nothing — **zero occurrences in the tree.** Gate A's *"three rulings"* are
  three **un**-rulings.
- **AND THE SHARPEST SPECIMEN: two of the relayed items are one line of one
  printed dict.** *"`contracts::isdigit`'s 80"* and *"`criteria/people`'s 27"*
  are `('Cn','Nd'):80` and `('Cn','Lu'):27` — **adjacent entries** of the
  Unicode 15→16 category-churn dict printed at
  `door-the-unicode-table-round-2026-08-30.md:419-421`, harvested and re-attached
  to two unrelated symbols. Both numbers re-derive perfectly; **neither claim
  exists.** This is the same welding that produced *"5,812 across 63 sites"* from
  two independent measurements in one comment block. **The failure mode is not
  bad arithmetic — it is numbers travelling without the sentence that gave them
  meaning.** The remedy is a convention, not a tool: **a number relayed out of a
  record travels with its unit and its subject, or it does not travel.**
- **And the file mints the defect it convicts.** F61 convicted four stale
  self-derived totals; `fix_plan.md:17383` then prescribes a replacement for F69
  that is **already wrong at `bd42c28`**, and the `has_visible_character`
  disclosure falsified its own grep by containing the number it published.
  *"a number computed from the size of this FILE or the SUITE is never
  information about the SUBJECT"* — the triage at `:17337` is correct, and the
  ledger keeps failing its own predicate.

**Say it plainly: a meaningful fraction of this ledger is stale, and it is a
finding about the record-keeping, not about the code. The code is in better
shape than the ledger claims.** Of everything relayed, exactly **two** items
turned out to be both real and cheap — and **neither was on the ledger at all**
(the 98/99 contradiction and the founder-docket header count). **The instrument
is finding phantoms while missing one-character defects sitting in the files it
is about.**

**The cheapest structural remedy, and it needs no new machinery:** the banner
tail already knows how to close an item — it just closes it 146 lines away from
where it opened it. **A closure that edits nothing but appends the closing
banner's line number beside the open claim would have retired F61, F62, the
21-name table, and both census phantoms from this audit's surface before it
started.** `fix_plan.md` is append-only, so this is a convention for the *next*
banner, not a retrofit.

---

## THE ONE ITEM I WOULD WORK NEXT

**MEDIUM-1's two `_CLOSES` rows — `packages/spine/tests/test_fictional_register.py`.**

Judged by the two test questions, not by ease:

- **(a) Is it a guard whose SILENCE and SUCCESS are indistinguishable? YES —
  and it is the only item here where that is *driven to zero*.** `_CLOSES`
  publishes its property as *"every row GREEN unstripped, EVERY ROW RED for at
  least one strip."* Remove the `cases` arm of `_module_scope` and **0 of 13
  rows red**. Cap the recursion at one level and **0 of 13 rows red**. The
  controls prove the table is otherwise sharp: removing `handlers` alone reds
  exactly 1 row, and removing the descent entirely reds 4. **Two capabilities of
  the walker are asserted by a docstring, claimed by a manifest, and checked by
  nothing.**
- **(b) Is it a number nobody can re-derive? No — and that is a virtue here.**
  The cure is two rows in an existing 13-row table whose shape is already
  written down. Nothing about it rots.
- **It is the only real-and-open item that is not founder-blocked, not
  record-sealed, and not stale.** Items 8–10 are the founder's by explicit
  refusal on the record; item 6 needs a new record rather than a maker; item 5's
  hole is real but its *price* must be re-derived before anyone can size it.
- **And it is this campaign's own thesis turned on the campaign's own guard.**
  The file's comment at `:812-819` says it out loud — *"DOES THE GUARD'S SILENCE
  DIFFER FROM ITS SUCCESS? … A claim that is not probed cannot be written down,
  because the claim IS the probe."* Two claims are written down that are not
  probed. **The next hand should make the file obey its own sentence.**

**THE RUNNER-UP, AND WHY IT LOST.** `assertIn("EIGHT", self.doc)`
(`test_tranche_stop_law.py:486`, finding 9 above) also answers (a) YES on a
drive — the live sentence can be falsified and the pin still passes, because
"EIGHT" survives inside "EIGHTEEN" in struck-through history. It is cheaper than
MEDIUM-1 and a door has already named it. **It loses on blast radius.** That pin
guards one count in one docstring. `_CLOSES` guards the closure that decides
`test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` — and if the closure goes
blind, that test's own error message is the thing that comes true: *"the empty
intersection below is SILENCE, NOT SUCCESS."* **Take MEDIUM-1 first; take the
EIGHT pin in the same round if the hand has room, because the two cures are the
same shape — replace a claim nothing can red with one something can.**

**One warning for whoever takes it:** the same file's `_reads` locals-subtraction
strips are unwitnessed by the same 13 rows (finding 7 above), and the `_CLOSES`
manifest's *"four arms"* will still under-count the walker's five after the two
rows land unless the sentence is fixed with them. Two rows fix MEDIUM-1; they do
**not** fix those. Size the round for MEDIUM-1, name the rest as still open, and
do **not** carry the binding-walker's *"17 instances across 212 files"* price
into the round — **it re-derives to 3 instances in 2 files.**
