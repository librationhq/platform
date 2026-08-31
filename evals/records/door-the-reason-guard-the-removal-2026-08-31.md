# DOOR RECORD — THE REASON GUARD, THE REMOVAL (2026-08-31)

## THE ONE-LINE VERDICT

**CONFIRM. NO FATAL IS OPEN.** The removal is real and complete: the subject's
Python is byte-identical to the pre-round baseline by AST and by line, the row
and both helpers are gone and are not rebuilt in another shape, nothing else in
the tree consumed them, and the two false sentences that lived in the SHIPPED
FILE left with them. Subject **`Ran 22 tests` OK**, shard 6 **`Ran 312 tests`
OK**, each falling by exactly one. **Prose fell to two below the baseline and
code is exactly baseline.**

**Six findings, none FATAL, and the heaviest is in the MENU rather than in the
code.** The maker's closing claim — *"The only version that is not a strict
superset of (B) IS (B)"* — is **FALSE as stated**, refuted on this door's own
instrument over 744 expressions. Its **derivation is right**; the derivation
proves the collapse at the scope the row itself used, and the maker then
extended a scoped result into a universal one. **A lawful strict middle
exists.** It is invisible on this tree, which is why the practical consequence
survives and the sentence does not.

**This lane is safe to land.** What is not safe is one sentence on the founder's
desk, named below with the words to replace it.

---

## HYGIENE

`docker info` answered **FIRST** — exit 0, server **29.7.2**, 10 containers, 1
running — before any suite. `SPINE_TEST_WORKER=119` throughout, never unset,
never another number. **Every DB suite ran SERIALLY**: the subject at open, then
shard 6 as ONE invocation, then the subject at close — one process at a time on
this worker, never two, so no result below can be two of this hand's own
processes racing.

**`run_shard()` was NEVER called.** Shard 6's membership was taken from
`evals/statespec_shards.py`'s own `discover()` and `partition()` and audited by
its own `check_complete()` (**109 modules**, widths **`[19,18,18,18,18,18]`**,
`check_complete -> []`). The 18 modules were then named on one `unittest`
command line by hand.

`python3 -B` and `PYTHONDONTWRITEBYTECODE=1` on every drive; every run captured
whole with `> file 2>&1`; no compound `&` chains; every glob quoted.
**`.pyc`: 207 at open, 207 at close.**

**`spine-the62` was never touched** — never named, never read, never listed by
`docker rm`/`stop`/`prune`. Nothing was `pkill`ed. The only container this hand
used is `spine-intake-test-pg-119`, which `start_db()` mints and owns.
`spine-intake-test-pg-118` was seen once in `docker ps` and left alone.

**Every fixture is OUTSIDE the repo**, in `~/Downloads/o1a-door119-fx/`:
`collapse119.py`, `price119.py`, `floor119.py`, their captures, and the sentinel
sheets. **The repo tree was never edited.**

**All twelve §22 sentinels `test -e`'d and sha'd at open AND close, plus all 33
files under `sheets/` — `diff` EMPTY, byte-identical.** Every one of the twelve
resolved to a real file; none is a phantom path. HEAD `83f603d` at both ends.

**EXACTLY ONE NEW FILE was written by this hand: this record.** `fix_plan.md`
was not touched. No other record was edited — the five dirty records are named
below and not one byte of any of them was changed.

---

## CHARGE ONE — IS THE CODE REALLY BACK TO BASELINE · **CONFIRMED, BY DIFF AND BY AST**

### The diff, not the eye

```
$ git diff packages/spine/tests/test_reason_visible.py
 1 file changed, 23 insertions(+), 25 deletions(-)
@@ -593,35 +593,33 @@       <- the ONE hunk
```

**ONE hunk. Every changed line begins `#:`.** The hunk opens inside the ceiling
note and closes on the unchanged context line `_OPAQUE_ALT = re.compile(r"\|")`.
No `def`, no `class`, no assertion, no docstring is on either side of it.

Three independent instruments agree:

| instrument | baseline `f434061…` vs close `eb2e8aa…` |
|---|---|
| `ast.dump(ast.parse(src))` | **IDENTICAL** |
| every non-comment, non-blank line, as a list | **EQUAL — 1148 vs 1148** |
| `git diff` | one hunk, comments only |

The AST comparison is the one that settles docstrings: a docstring is an AST
node, so *identical ASTs* means the removed row's 31-line docstring and the two
helper docstrings are gone and **no surviving docstring moved a character**. In
particular **`ungated`'s body is the baseline's text, not merely the baseline's
behaviour** — it is inside an identical AST and inside the equal line list.
**CONFIRMED, and this door did not take it on the maker's word or on
inspection.**

### Gone, and not rebuilt in another shape

| symbol | hits across every `.py` in the tree |
|---|---|
| `certifications` | **0** |
| `_carries(` — the call or the def | **0** |
| `test_no_act_certifies…` | **0** |

The 20-odd surviving `_carries` grep hits are all unrelated **test-method
names** in other modules (`test_the_beat_carries_the_clock`,
`test_every_ratified_sentence_carries_ITS_MARKER_in_that_file`, …) — the English
word inside an identifier, not the helper. `ungated` survives at line **741**,
where the baseline had it.

**Nothing else in the tree consumed them.** No module imports
`test_reason_visible`. The only cross-file mentions are three comment lines in
`test_console_design.py` explaining that the dependency runs the **other**
way — that module is the importee, and the subject imports `acting_panels`,
`_REASON_STATE`, `_mask_noncode` and `panel_source` **from** it. There was no
consumer to break, and this door widened the check rather than inheriting it.

### The suites, SERIALLY, `SPINE_TEST_WORKER=119`

| run | result |
|---|---|
| **the subject** at open | **`Ran 22 tests in 32.687s` · `OK` · exit 0** |
| **shard 6**, all 18 modules, ONE invocation | **`Ran 312 tests in 355.781s` · `OK` · exit 0** |
| **the subject** at close | **`Ran 22 tests in 32.833s` · `OK` · exit 0** |

**22 is 23 minus one and 312 is 313 minus one.** Both fall by exactly one and
nothing else moved. The 22 was also audited by hand against the file's own
method list — 5 `Predicate` + 4 `ConsoleGateIsShared` + 4 `Acts` + 5 `Routes` +
1 + 1 + 2 = **22**, so the count is a census here and not just a printed number.

---

## CHARGE TWO — THE FLOOR DRIVE · **CONFIRMED EXACTLY, ROW FOR ROW**

Re-driven independently. The copy is built from `inspect.getsource` of the
SHIPPED act row, with **the 11-line block from `# A panel that yields no ACT
passes exactly like one that does.` through the closing paren of
`assertTrue(acts, …)`** textually removed and nothing else. The copy is exec'd
against the module's own globals, so a monkeypatch reaches both columns
identically. **Two inner `assertTrue` calls survive in the copy**, counted, so
it is not a vacuous shell. Every sabotage is a patch on the imported module,
undone after each case; **the repo was never edited.**

| sabotage | ACT ROW (real) | THE SAME ROW, FLOOR REMOVED |
|---|---|---|
| **CONTROL** — nothing stubbed | PASS | PASS |
| **`blocks() -> []`** (the 2026-08-30 defect, by name) | **RED** | **PASS** ← load-bearing |
| **`_panel_source -> ''`** | **RED** | **PASS** ← load-bearing |
| **`_REASON_STATE` never matches** | **RED** | **PASS** ← load-bearing |
| `sent_reasons() -> set()` | RED | RED |
| `arming_edges() -> []` | RED | RED |
| *(patches removed)* real row | PASS | — |

**The floor is load-bearing on exactly three blindnesses, and they are exactly
the three named.** The control passes both columns, so the copy is faithful and
the red tracks the sabotage rather than the surgery; the last two red in BOTH
columns, so the copy still carries its inner assertions. **The maker's claim is
confirmed to the row: the four lines the census row declined to copy are what
makes the act row's own sentence — *"there is nothing left to be short of"* —
true of it.** That sentence survives at line **917**, inside the act row's
docstring, and this table is what earns it.

### MINOR 1 — *"exactly the three blindnesses the removed row passed green"*

The removed row passed green on **five** blindnesses, not three
(`blocks()->[]`, `_panel_source->''`, `sent_reasons()->set()`, `_REASON_STATE`
never matching, `acting_panels()->[]` — its door's own table). The **floor** is
load-bearing on three of them; on `sent_reasons()->set()` the act row reds by an
**inner** assertion the census row also omitted. The parenthetical names the
right three; the definite article over-claims the denominator. **Substance
untouched.**

### MINOR 2 — the surviving-hit cite is off by fifteen lines

The maker reports the one surviving *"nothing left to be short of"* at **line
932**. In the file that ships it is **line 917**. The hit itself, and the
reading of it, are right.

---

## CHARGE THREE — THE COLLAPSE PROOF · **THE DERIVATION IS RIGHT. THE CLAIM IS FALSE. SEVERE.**

Driven on the module's own `_parse`, `_disjuncts`, `_tight` and `_OPAQUE_ALT`
over a **744-expression** corpus (a wrapper × operator × ternary cross-product
over twelve atom spellings). Five rules, all evaluated through the shipped
predicate rather than a model of it:

```
carries(a) = pos and want in tight(a) and no `|` in tight(a).replace(want,"")
bare(a)    = pos and tight(a) == want
R0         every conjunction has a CARRYING atom          (the shipped rule)
R3         every conjunction has a BARE atom              (fail-closed, the fork B)
ROW        R0, and every carrying atom is bare            (the removed row)
FIX-CONJ   "red only when no certified atom is bare", scope = the CONJUNCTION
FIX-EXPR   "red only when no certified atom is bare", scope = the EXPRESSION
```

### What is confirmed

- **`bare` implies `carries` on the real predicate: 0 violations in 744.** The
  lemma the whole argument rests on is driven here, not inherited.
- **`FIX-CONJ` and `R3` disagree on 0 of 744.** **THE COLLAPSE IS REAL.** At the
  scope the row itself used — *"no atom anywhere in an accepted **conjunction**
  may have been guessed at"* — the narrowest repair **is** fail-closed
  `ungated`, exactly as the maker derives, and the maker's three-case
  enumeration is a correct proof of it.
- **The row is a strict superset of the fork: 48 expressions where R3 greens and
  the row reds, and 0 the other way.** The maker's headline expression drives
  exactly as published:

| `(hasVisibleCharacter(reason) && Boolean(hasVisibleCharacter(reason))) && !sending` | |
|---|---|
| R0 — the shipped rule | **PASS** |
| R3 — fail-closed `ungated`, the fork (B) | **PASS** |
| the REMOVED row | **RED** |

  `ungated()` on it returns `[]`. **CONFIRMED EXACTLY.**

### **SEVERE — "The only version that is not a strict superset of (B) IS (B)" is FALSE**

The maker's own English sentence — *"red only when no certified atom is bare"* —
does not say what **scope** the quantifier ranges over. Read at the
**expression's** scope instead of the conjunction's it names a different rule,
and that rule is a genuine strict middle:

| over the same 744 expressions | count |
|---|---|
| **FIX-EXPR GREEN where R3 (B) RED** | **72** — so it blocks strictly LESS than (B) |
| **FIX-EXPR RED where R0 (A) GREEN** | **282** — so it blocks strictly MORE than (A) |
| R3 GREEN but FIX-EXPR RED | **0** |
| FIX-EXPR GREEN but R0 RED | **0** |

The two zeros are what make it a middle rather than a fourth corner: every green
of (B) is a green of FIX-EXPR, and every green of FIX-EXPR is a green of (A).
**(A) ⊋ FIX-EXPR ⊋ (B), strictly, in both directions.** The separators:

```
(gate && draft) || (Boolean(gate) && sending)     R0 PASS · FIX-EXPR PASS · R3 RED
Boolean(gate) && !sending                         R0 PASS · FIX-EXPR RED  · R3 RED
```

So a version exists that is **not** a strict superset of (B) and **is not**
(B). The universal sentence is refuted. Read literally it is refuted more
cheaply still — (A) itself is not a strict superset of (B) — which is a sign the
sentence was written for the scoped case and then stated without its scope.

### **AND THE RIDER THAT MUST TRAVEL WITH IT, because it is what keeps the ruling standing**

**FIX-EXPR differs from (B) only where a conjunction carries more than one
gate-bearing atom, or where the expression has more than one disjunct carrying
one.** On this tree there are **3 distinct gate atoms, all bare, and every one
of the 8 R0-green arming edges certifies on exactly one of them** — so
FIX-EXPR's greens and (B)'s greens coincide on **every expression the console
actually contains**, and its live cost is the same **zero** as (i)'s. **The
middle exists as a rule and is invisible as a choice.** That is the honest
sentence, and it is strictly stronger than the one the maker wrote, because it
survives being checked.

**Nothing was built.** The prober lives outside the repo and only reads the
shipped functions. This door recommends no rule.

---

## CHARGE FOUR — THE FOURTH OPTION · **EVERY LEG CONFIRMED FROM THE SEALED FILE, AND IT IS BOTH CHEAPER AND NARROWER THAN THE MAKER SAYS**

Read off `.github/workflows/ai-code-gates.yml`, sha
**`8212386c316d8bd0be02624f3ffcf73579427ef9e9a42a3e90a760a7863cb906`** — the
value the maker cites, and the value printed in §18's Registry row.

### The `gates` job — every leg CONFIRMED

| leg | verdict |
|---|---|
| **FIVE steps**, lines **48 / 51 / 55 / 74 / 92** | ✓ |
| step 4 (`The matrix must be exactly the partition width`) **installs nothing** — a pure shell `if [ "$JOB_TOTAL" != "$SPINE_SHARDS" ]` | ✓ |
| no `setup-node`, no `npm ci`, no `working-directory` anywhere in the five | ✓ |
| the matrix is **`shard: [1,2,3,4,5,6]` — six legs**, so `npm ci` would run **6× per CI run** | ✓ |
| **5 steps → 7** with `setup-node` + `npm ci` added | ✓ |
| `web/.gitignore:1` is `node_modules/`; `git ls-files web/node_modules` → **0** | ✓ |

**AND THE SEAL LEG IS STRONGER THAN THE MAKER STATES.** The workflow is not
merely a sealed file: it is an `EXECUTABLE` block inside §22 of
`3_Engineering.md` (**lines 1299–1484**), pinned by
`CANON_SECTION22_SHA256 = 631793ab…` in `evals/check_pins.py:148`. Its own
rules name who may move it — *"the founder, in a written amendment, in the SAME
ACT that lands the block change — never this file alone, never a delegate."*
**Option (ii) is not an expensive edit. It is an act reserved to the founder.**

### Does `web-tests` really carry node and a parser? — **YES, BOTH, DERIVED**

`web-tests` (lines **108–123**) has **four** steps:

| step | |
|---|---|
| 1 `actions/checkout@v4` (112) | the repo |
| 2 `actions/setup-node@v4` (113–117) | **node 22**, `cache: npm`, keyed on `web/package-lock.json` |
| 3 `npm ci` (118–120) | `working-directory: web` |
| 4 `npx vitest run` (121–123) | `working-directory: web` |

**Node: yes, explicitly.** **A parser: yes, and derived rather than assumed.**
The job cannot run at all without devDependencies — `npx vitest run` needs
`vitest` (a devDependency) and `web/vitest.config.ts` imports
`@vitejs/plugin-react` (a devDependency) at module scope. So `npm ci` here must
install devDependencies, and both parsers land: `typescript` **5.9.3** (declared
`^5.9.0`) and `@babel/parser` **7.29.8** (transitive, `dev: true`, one of 20
`@babel/*` entries). Both resolve on disk after `npm ci`, checked.

### Could the check live there? — **YES, and it would block a merge**

- **No seal is broken.** §22's manifest is five blocks — `loop.sh`,
  `evals/run_evals.py`, `.github/workflows/ai-code-gates.yml`, `.gitignore`,
  `evals/statespec_shards.py`. **`web/` is in none of them.**
- **It is a real gate, not an advisory one.** `success-condition` declares
  `needs: [gates, web-tests]` and refuses a non-success `web-tests` result by
  name (lines 150–160), *"never allowed to read as a pass"*.
- **Mechanically it fits**, with one exact constraint: `web/vitest.config.ts`
  sets `include: ['src/**/*.test.tsx']`. The file must be **`.test.tsx`** — a
  `.test.ts` would be collected by nothing and would be an F62 by construction.
- **A reason-law witness already lives there**: `web/src/console/reason.test.tsx`.

### **WHAT IT WOULD NOT REACH — and the first two are not in any record**

1. **THE LOCAL ORACLE WOULD NEVER RUN IT.** `vitest`, `npm` and `node` appear
   **zero times** in `evals/run_evals.py` **and** in `loop.sh`. The sealed
   workflow's own first line is *"the same oracle the loop runs locally blocks
   the merge"*, and its comment at lines 28–36 refuses the cheap alternative on
   exactly this ground: *"an oracle with an off-switch for one of its own rows
   is a fork of 'done' waiting for the day someone sets it."* A JS-side guard is
   **CI-only**: `./loop.sh` would print green with the guard never fired, and
   the property the §22 block exists to protect — one oracle, one meaning —
   would not hold for it. **This is the real price of option (ii)-cheap, and it
   is a price in the same currency the seal is denominated in.**

2. **THE PYTHON-SIDE ACT CENSUS DOES NOT CROSS.** `acting_panels()` is
   `sorted(ACT_PANELS)`, and `ACT_PANELS` is a Python `frozenset` of six names
   at `test_console_design.py:74–77`. **`ACT_PANELS` and `acting_panels` appear
   zero times anywhere under `web/`**, and no generated artifact carries them
   across. A JS guard would need a **second declaration** of the census — the
   exact drift the subject's own comment forbids by name: *"ONE definition,
   shared, never two that can drift."* And a drifting act census is not a
   hypothetical here: it is the 8 → 6 defect this file already survived.

3. **The shadowing ceiling stays open** — *binding ⇒ shadowed* reds **28 of 28**
   honest references (`kind: module`), and only import-source resolution
   separates all five cases. **Inherited from the two prior doors; not
   re-driven here.**

4. **It would cross a line the tree has already drawn.**
   `web/src/console/reason.test.tsx`'s own header assigns the halves: *"The
   python witness `test_reason_visible.py` pins the STRUCTURE … This file pins
   the BEHAVIOUR."* A static-parse structural guard in the JS job moves the
   structural half across that line. Not a blocker; a thing the founder should
   be told he is deciding.

5. **MINOR — a sealed number is already stale, and nothing watches it.** The
   sealed comment at lines 102–104 records *"226 tests across 9 files"*. The
   tree tracks **10** `*.test.tsx` files today (`web/src/a11y.test.tsx` landed
   2026-08-30, after the 2026-08-29 wiring). It is a comment inside a sealed
   block, mirrored as a comment at `evals/check_pins.py:141`, and **no test
   compares it to the tree**. So adding a JS guard breaks no seal and reds
   nothing — and also widens a count that nothing has ever checked.

---

## CHARGE FIVE — THE MENU'S PRICES · **RE-DERIVED**

### (i) Fail closed — let `ungated` require the bare atom

- **Cost on this tree today: ZERO. CONFIRMED EXACTLY.** Driven through the
  module's own functions over every `.ts`/`.tsx` under `web/src`:
  **26 files · 31 arming edges · 50 atom occurrences · 12 distinct atoms · 3
  touching the predicate — `(reason)`, `(assignee)`, `(card)` — and 3 of 3 are
  the BARE call.** The twelve distinct atoms reproduce the prior door's list
  exactly. Every shape (i) reds occurs **0** times across all **28** tracked
  `.ts`/`.tsx`: `useMemo` 0 · `Boolean(` 0 · `=== true` 0 · `!== false` 0 ·
  `as boolean` 0 · `!!` 0.
- **Lawful cost: 5.** On an 11-shape lawful set built independently by this
  door, fail-closed reds **exactly the five the maker and its door name** —
  `useMemo(gate && !sending)`, `Boolean(gate)`, `gate === true`,
  `gate !== false`, `(gate as boolean)` — every one of them **R0-GREEN today**.
  (A sixth shape in this door's set, `sending ? false : gate`, reds under R3
  **and under R0**, so it is not a cost of the fork. **5 of 11 is the marginal
  number and it is the right one.**)
- **What it buys: 11 of the 15 disclosed escapes stop being green.** Driven over
  the file's own list — see Charge Six.
- **What it costs in kind: CONFIRMED.** `useMemo(() => hasVisibleCharacter(reason)
  && !sending, [reason])` is **R0 GREEN / fail-closed RED** — the accusation
  *"your control is not gated"* printed on a control that provably is.

- **MINOR 3 — the lawful class is described textually and it is structural.**
  Both records say the class is *"every expression whose tight text is not
  character-identical to the bare gate."* **`!!hasVisibleCharacter(reason)` is a
  counterexample**: its text is not identical and fail-closed **GREENS** it,
  because `_disjuncts` pushes `!` inward by De Morgan and the atom underneath is
  bare. The class is *"every expression some disjunct of which holds no bare
  positive gate atom"* — still open, still uncountable, but not a claim about
  characters. The sentence going to the founder should say the structural one.

### (ii) Node into the Python shard

- **Cost: an edit to a §22 sealed block, which is a founder-only act** — 5 steps
  to 7, `npm ci` **6× per CI run** on a 6-wide matrix, 0 tracked `node_modules`.
  All CONFIRMED above.
- **What it buys: 0 of 14 escapes green, 1 of 11 lawful red.** **INHERITED from
  the door that measured it. This door ran no parser** — see the disclosures.
- **What it does NOT buy: shadowing stays open** (28 of 28 `kind: module`).
  Inherited.
- **The cheaper shape — `web-tests` — is real, and its two true prices are named
  in Charge Four**: it leaves the local oracle blind, and it cannot see the
  Python act census.

### (iii) Accept the ceiling

- **11 of 15 disclosed entries stay GREEN under R0. CONFIRMED, driven.** Among
  them, **one arms the control ALWAYS** — entry 15,
  `useCallback(() => hasVisibleCharacter(reason), [reason])` — and **two arm it
  precisely while the reason is invisible**: entry 13 `Boolean(!gate)` and entry
  14 `useMemo(() => !gate, [reason])`. All three drive **R0 GREEN** here.
- **Live cost today: ZERO occurrences.** Nothing in the console writes one.
- **This is the status quo and it is what the tree ships as of this record.**

---

## CHARGE SIX — THE CORRECTED NUMBERS AND THE WITHDRAWALS

| claim | this door |
|---|---|
| **13 call sites; 19 was a grep line count (19 = 6 imports + 13 calls)** | **CONFIRMED EXACTLY** — 19 lines, 6 `import` lines, 13 `useCallback(` sites |
| **`stop` ×7, not ×6 — the MINOR against the predecessor door** | **CONFIRMED EXACTLY.** `CaseRoom.tsx:406`, `CaseRoom.tsx:699`, `ConsoleShell.tsx:331`, `Dispatch.tsx:156`, `Escalations.tsx:156`, `Holds.tsx:182`, `Quarantine.tsx:167`. With `onActed` ×2, `onReadmitted`, `onResolved`, `refresh`, `reload` that is **13**. The door's `stop ×6` summed to 12 against its own published total of 13. **The maker is right and the door owes this one line.** |
| **the `gates` job has FIVE steps, lines 48/51/55/74/92, step 4 installing nothing** | **CONFIRMED EXACTLY** |
| **`typescript` `^5.9.0` IS declared at `web/package.json:25`; the undeclared-package leg is DROPPED and LEG 2 ALONE carries** | **CONFIRMED EXACTLY** — line 25, in a manifest of 3 deps and 10 devDeps. Leg 2 is the binding one and the shipped note now argues only it |
| **R0 greens 11 of 15 entries (11 of 14 expressions)** | **CONFIRMED EXACTLY** — driven over the file's own fifteen. The four reds are entries 1, 2, 5, 6, all `\|`-bearing |
| **the 15-vs-14 ambiguity reconciled without moving a number** | **CONFIRMED, and it reads out of the file itself.** Entry 5 (`const check = () => …\|\| draft; const ready = check()`) is **two statements**, so 15 entries are 14 expressions — and it is `\|`-red on either count, so the numerator is **11 either way** |
| **lawful cost 5 of 11** | **CONFIRMED as the marginal figure**, on this door's own set, the same five by name — with MINOR 3 above on how the class is described |
| ***"the two red the same inputs"* refuted; `(gate && Boolean(gate)) && !sending` gives R0 PASS / R3 PASS / removed row RED** | **CONFIRMED EXACTLY**, and widened: **48 expressions where the fork greens and the row reds, 0 the other way** |
| **the third named cut WITHDRAWN — *"a reduction of unshipped material is not a removal"*** | **CONFIRMED as correct in principle**, and this door likewise cannot reach the 43-line draft. Nothing turns on it: the docstring in question left the file with the row |
| **skip-if-absent = F62, cited to `test_section22_seal.py:43-44` T6** | **CONFIRMED EXACTLY.** The quote *"a skip that always skips is / the silent pass this whole repair exists to kill"* spans lines **43–44** verbatim, inside the T6 paragraph — which is why the cite is a range |

### The growth · **EVERY PUBLISHED FIGURE MATCHES EXCEPT ONE COLUMN**

Independent instrument (`ast` for docstrings, `tokenize` for comments, blank
lines excluded from both), driven against the baseline materialised from
`83f603d`:

| | prose | code | ratio | share |
|---|---|---|---|---|
| **baseline `f434061…`** | **798** | **673** | **1.1857** | **54.25%** |
| **close `eb2e8aa…`** | **796** | **673** | **1.1828** | **54.19%** |
| **delta** | **−2** | **0** | −0.0029 | −0.06pp |

**Prose fell to two below the baseline and code is exactly baseline — CONFIRMED
to four decimal places on an instrument the maker did not write.** The share is
`prose/(prose+code)`, and `798/1471 = 54.25%` reproduces exactly.

### **MINOR 4 — the `total` column is one greater than the file's line count**

`wc -l` returns **1578** for the baseline and **1576** for the close; both files
end in a newline and `splitlines()` agrees. The records publish **1579** and
**1577** — off by exactly one in every row, and **both the maker and its door
carry it**, which is the signature of a `split("\n")` trailing empty. **No
conclusion moves**: the delta is −2 either way, the ratio and the share never
use that column. But `1577` is not what `wc -l` prints, and it is a number a
founder can check in one command.

---

## PART SEVEN — WHAT THE OTHER RECORDS OWE. NAMED, NEVER EDITED.

Five records in the tree are dirty, not landed. **Not one byte of any of them
was touched by this hand.**

1. **`door-the-reason-guard-census-row-2026-08-31.md`** — its **two FATALs are
   discharged** and this door says so plainly: both sentences are **out of the
   shipped file** (`grep` returns one surviving *"nothing left to be short of"*,
   at line **917**, in the sibling act row, where Charge Two's table proves it
   true). It **owes one line**: its `useCallback` composition list says
   `stop ×6`, summing to 12 against its own correct total of 13. There are
   **seven**. Its ruling of Charge Five is upheld here and re-driven.
2. **`door-the-reason-guard-fail-closed-2026-08-31.md`** owes, unchanged from
   what its successor named: **the withdrawal of *"DRIVEN CLOSED"*** (28 of 28
   honest references red under *binding ⇒ shadowed*), and **naming
   import-source resolution as an owed third step**. Its headline — a real parse
   closes the class — is **not overturned** and this door does not touch it.
3. **`maker-the-reason-guard-the-census-row-2026-08-31.md`** owes the three
   corrections its successor published and the withdrawal of *"it reds the same
   inputs a fork would."* Its measurement half is confirmed again here.
4. **`maker-the-reason-guard-fail-closed-2026-08-31.md`** — nothing new is owed
   from this round.
5. **`maker-the-reason-guard-the-removal-2026-08-31.md`** — the subject of this
   record. It owes the four MINORs and the one SEVERE named above, and its
   removal accounting is confirmed in full.

---

## IS ANYTHING HERE UNSAFE TO PUT IN FRONT OF THE FOUNDER?

**YES — ONE THAT MATTERS AND THREE THAT ARE CHEAP.** The predecessor's three
unsafe claims are all **discharged**: the two false sentences left the shipped
file with the row, and the 14/14 is now 11 of 15, driven and confirmed.

1. **SEVERE — *"The only version that is not a strict superset of (B) IS (B).
   There is no middle to take."*** **DO NOT SEND AS WRITTEN.** It is the
   sentence that tells the founder the lane is finished, and it is false: a
   strict middle exists. **SEND THIS INSTEAD, which is true, driven, and
   stronger:** *"At the scope the row used — per conjunction — the narrowest
   repair collapses exactly into fail-closed `ungated`; 0 disagreements over
   744 expressions. A middle does exist at the expression's scope, and on this
   console it is invisible: all 3 gate atoms are bare and every certifying edge
   certifies on exactly one of them, so it greens and reds precisely what
   fail-closed does. There is a middle in the rule and no middle in the
   choice."*

2. **MINOR — the totals `1685 → 1577`.** The file has **1576** lines. Send the
   deltas, the prose figures and the ratio, all of which are exact; the absolute
   `total` column is +1 in every row.

3. **MINOR — *"the lawful class is every expression whose tight text is not
   character-identical to the bare gate."*** `!!gate` refutes it. Say the class
   structurally.

4. **MINOR — *"the three blindnesses the removed row passed green."*** It passed
   green on five; the floor is load-bearing on three. Name the three, drop the
   definite article.

**SAFE TO SEND, and this door certifies each:** the whole removal accounting
(AST-identical, non-comment lines equal, one comment-only hunk, symbols gone and
not rebuilt, no consumer anywhere, 22 and 312 falling by exactly one) · the
floor table row for row · the per-conjunction collapse · the row being a strict
superset of the fork, with its expression and with 48-vs-0 behind it · **every
leg of Charge Four**, including the five steps, the founder-only seal, the 6×
`npm ci`, and `web-tests` genuinely carrying node, a parser and a merge-blocking
result · the two things it would not reach — the local oracle and the act census
· the census `26 · 31 · 50 · 12 · 3 · 3-of-3 · 28` and the six zero-occurrence
idioms · 13 call sites and `stop` ×7 · `typescript` at `web/package.json:25` and
leg 2 alone carrying · 11 of 15 = 11 of 14 with its reconciliation · the F62
citation at `test_section22_seal.py:43–44` · prose 798 → 796, code 673,
1.1857 → 1.1828.

---

## THE CLOSE

Subject at open **`Ran 22 tests in 32.687s` · `OK` · exit 0**, at close
**`Ran 22 tests in 32.833s` · `OK` · exit 0** — the tree never having been
edited by this hand, so the two runs bracket a file this door only read.

**Shard 6 in full, all 18 modules, ONE serial invocation,
`SPINE_TEST_WORKER=119`: `Ran 312 tests in 355.781s` · `OK` · exit 0.**

`test_fictional_register` on this record: **`Ran 7 tests in 3.121s` · `OK`**.

Twelve §22 sentinels plus all 33 files under `sheets/` sha'd at open and at
close — **`diff` EMPTY, byte-identical.** `.pyc`: **207 at open, 207 at close.**
HEAD `83f603d` at both ends. `spine-the62` never touched.

Subject sha at close, unchanged from the maker's:
`eb2e8aafe56b17a1375198462c89906c0478c3c36b162fe6e3d1c4d31a5632fd`.
Baseline: `f4340618ee5296fe4a55a2bf191b4675266e6bee33bfffbb0046843e68e2f604` —
**re-derived from `83f603d` here, and matching the maker's own out-of-repo
baseline fixture byte for byte.**

`git status --porcelain` at close names exactly **seven** paths: the subject,
the three maker records, the two prior door records, and this one.

---

## WHAT THIS DOOR COULD NOT FULLY DERIVE

1. **CI behaviour is read from the workflow file, not observed.** No CI run was
   triggered. Every availability finding is read off `ai-code-gates.yml`,
   `web/package.json`, `web/package-lock.json`, `web/.gitignore`,
   `web/vitest.config.ts`, `evals/run_evals.py`, `loop.sh` and `git ls-files` —
   files in the tree, sha'd and quoted. That a `web-tests` run installs
   devDependencies is **derived** from the job being unable to run without them,
   not observed on a runner.

2. **The round-open figures 851 / 721 / 1685 are NOT re-derivable by this hand.**
   The round-open file (`17bf870…`) exists in no artifact this door can reach —
   the maker's own out-of-repo fixture directory holds only
   `subject-BASELINE.py` (`f4340618…`, matching git). The figures are
   corroborated by the prior door's independent table and by arithmetic against
   the close this door measured directly; **they are inherited, not measured.**

3. **`R5real`'s accuracy figures — 0 of 14 escapes, 1 of 11 lawful — are
   INHERITED.** This door ran **no** JavaScript parser. Building one to price a
   rule the availability derivation already retires for this module would have
   been an unearned artifact, and the two prior doors' figures agree with each
   other.

4. **The shadowing ceiling (28 of 28 `kind: module`) is INHERITED**, driven
   twice on two instruments by two prior hands and not re-driven here.

5. **The 15-entry escape set and the 11-shape lawful set are CONSTRUCTIONS, and
   this door's lawful set is its own, not the maker's.** No population drawn
   from this tree can be otherwise: the tree holds exactly one gate spelling.
   The figures that depend on no construction — **26 · 31 · 50 · 12 · 3 ·
   3-of-3 · 28 · six zero-occurrence idioms · 19 = 6 + 13** — are the ones the
   menu leans on, and every one was re-driven here.

6. **The 744-expression corpus is this door's own**, a cross-product over twelve
   atom spellings. It is sufficient for what it is used for: **one** case where
   (A) passes, (B) passes and the row reds establishes the superset, and **one**
   case where (B) reds and FIX-EXPR passes establishes the middle. Both are
   printed above by name. The magnitudes 48, 72 and 282 are properties of this
   corpus, not of the tree.

7. **The floor drive re-executes the act row's own source with one block
   textually removed.** That is a faithful copy of the shipped row minus eleven
   lines, not the shipped row — the standard confound of source surgery. It is
   guarded three ways: the CONTROL passes both columns, two sabotages red in
   both columns, and the copy's surviving inner `assertTrue` calls were counted
   (2) before it was run. A silently broken copy would have shown PASS on all
   six.

8. **`acting_panels() -> []` silences the act row too.** Its guard lives in
   `test_console_design.py`, a different module, and `acting_panels()` returns a
   hard-coded frozenset, so the stub is not a reachable edit. **Named as a
   shared ceiling, inherited, not re-driven.**

9. **Whether the six red-able idiom shapes stay at zero occurrences is not
   derivable.** That they occur zero times today is measured across all 28
   tracked files.

10. **`Dispatch.tsx:547` was not re-chased.** Settled on three independent
    grounds by an earlier door. Inherited.
