# MAKER RECORD — THE REASON GUARD, THE REMOVAL (2026-08-31)

## THE ONE-LINE VERDICT

**THE ROW IS OUT. This round is a NET DELETION and it deletes more than it
was asked to.** `test_no_act_certifies_on_an_atom_this_guard_cannot_read` is
removed, `certifications` is removed, `_carries` is un-lifted back into
`ungated`, and the two false paragraphs that lived in the SHIPPED FILE went
with them. **The subject's code is now byte-identical to the pre-round
baseline** — `diff` over everything below the ceiling note is empty. The only
thing left of the round is prose, and prose FELL: **798 → 796**.

The door was right on both FATALs and this hand re-drove both rather than
taking them on the door's word. The superset is confirmed **on this hand's own
instrument, in one expression** (below). The ruling is accepted without
argument: **a rule that blocks strictly more than option (B) is not between
(A) and (B), and an `assertEqual` in a required shard row certifies the
build.**

---

## HYGIENE

`docker info` answered **FIRST** — exit 0, server **29.7.2** — before any DB
suite. `SPINE_TEST_WORKER=118` throughout, never unset, never another number.
**Every DB suite ran SERIALLY**: the species drive, then the subject, then
shard 6, then the subject's own close is the same run as its open here because
the tree was edited before either — one process at a time, never two on this
worker, so no result below can be two of this hand's own processes racing.

`python3 -B` and `PYTHONDONTWRITEBYTECODE=1` on every drive; every run captured
whole with `> file 2>&1`; no compound `&` chains; every glob quoted.
**`.pyc`: 207 at open, 207 at close.**

**`spine-the62` was never touched** — read once by `docker ps -a --format`,
`Exited (255)`. Nothing `rm`'d, `stop`'d, `prune`d or `pkill`ed by this hand.
The only container this hand used is `spine-intake-test-pg-118`, which
`start_db()` mints and owns.

**Every fixture is OUTSIDE the repo**, in `~/Downloads/o1a-mk118-fx/`:
`growth118.py`, `price118.py`, `species118.py`, `census118.py`,
`subject-BASELINE.py`, and their captures.

**All twelve §22 sentinels plus all of `sheets/` sha'd at open AND close —
`diff` EMPTY, byte-identical.** Every one of the twelve resolved to a real
file. HEAD `83f603d` at both ends.

**EXACTLY ONE NEW FILE was written by this hand: this record.** One edited
file: the subject. `fix_plan.md` was not touched.

---

## PART ONE — THE REMOVAL, AND ITS VERIFICATION

### What came out

| | lines | why |
|---|---|---|
| `test_no_act_certifies_on_an_atom_this_guard_cannot_read` | **−77** | the ruling |
| `certifications` | **−9** | nothing else called it |
| `_carries` (un-lifted back into `ungated`) | **−9 +3** | its only remaining caller was `ungated`; the lift existed so `certifications` could share the decision |
| the ceiling note's row-and-parser paragraphs | **−42 +27** | two of them named the removed row; one was a closed accounting of an open class |

**No other module in this repo imports `test_reason_visible`** — driven, and
`certifications`, `_carries` and `ungated` appear nowhere else in the tree
(every other `ungated` hit is the ordinary English word in an unrelated
module). There was no consumer to break.

### The code is back to baseline, exactly

```
$ diff <baseline @ 83f603d> packages/spine/tests/test_reason_visible.py
```
returns **one hunk, in the ceiling note only**. Every line of Python — every
function, every row, every assertion — is byte-identical to
`f4340618ee5296fe4a55a2bf191b4675266e6bee33bfffbb0046843e68e2f604`. In
particular `ungated`'s body is character-for-character the baseline's again,
so its contract is not merely untouched in behaviour, it is untouched in text.

### The suites, SERIALLY, `SPINE_TEST_WORKER=118`

| run | result |
|---|---|
| **the subject** — `packages.spine.tests.test_reason_visible` | **`Ran 22 tests in 34.518s` · `OK` · exit 0** |
| **shard 6 in full, all 18 modules, ONE invocation** | **`Ran 312 tests in 354.682s` · `OK` · exit 0** |

**22 is the baseline's 22** — the predecessor's 23 minus the removed row —
and **312 is the predecessor's 313 minus the same row.** Both numbers fall by
exactly one and nothing else moved.

Shard 6's membership was taken from `evals/statespec_shards.py`'s own
`discover()`/`partition()` and audited by its own `check_complete()` (109
modules, `[19,18,18,18,18,18]`, complete **OK**). The 18 modules were then run
BY HAND under worker 118 rather than through `run_shard()`, because
`run_shard()` overrides `SPINE_TEST_WORKER` with the shard index — **workers
1–6, which are the LANDING GATE's.** The sealed file directs exactly this:
*"run a single worker by hand with `SPINE_TEST_WORKER=N` — hand-runs stay
outside this [lock]."*

### THE TWIN QUESTION, on the row that REMAINS — and it is not rhetorical

*Is this a check whose SILENCE and whose SUCCESS are indistinguishable?*

The sibling act row's outer floor **is there** (`assertTrue(acts)`, per panel)
and this hand did not take that on inspection. It drove the row against every
blindness the door found at or above the act, and then drove **a copy of the
same row with that floor cut out**, built from the row's own shipped source:

| sabotage | ACT ROW (real) | THE SAME ROW, FLOOR REMOVED |
|---|---|---|
| **CONTROL** — nothing stubbed | PASS | PASS |
| **`blocks() -> []`** (the 2026-08-30 defect, by name) | **RED** | **PASS** ← |
| **`_panel_source(…) -> ''`** | **RED** | **PASS** ← |
| **`_REASON_STATE` never matches** | **RED** | **PASS** ← |
| `sent_reasons() -> set()` | RED | RED |
| `arming_edges() -> []` | RED | RED |

**The floor is load-bearing on exactly three blindnesses, and they are exactly
the three the removed row passed GREEN.** The control passes both columns, so
the red tracks the sabotage and not the harness. The act row's own sentence —
*"there is nothing left to be short of"* — is TRUE of that row, and it is true
because of the four lines the census row declined to copy.

---

## PART TWO — THE FINDINGS THAT SURVIVE, WITH THEIR NUMBERS CORRECTED

### 1 · The fourteenth escape — CONFIRMED, and the site count corrected

`useCallback(() => hasVisibleCharacter(reason), [reason])` is always truthy,
so `!ready` is always false and the control is **ARMED ALWAYS**; today's `|`
rule GREENS it. Re-derived here through the module's own `ungated`: **GREEN**.
It stays in the file's disclosed set.

**CORRECTION, re-derived: "19 `useCallback` sites" is a GREP LINE COUNT.**

| | |
|---|---|
| `grep -rn useCallback web/src` — LINES | **19** ← the number both predecessors published |
| of those, `import { useCallback, … } from 'react'` lines | **6** |
| **CALL SITES** (`grep -o 'useCallback('`) | **13** |

19 − 6 = 13, and the 13 enumerate exactly: `stop` ×7, `onActed` ×2,
`onReadmitted`, `onResolved`, `refresh`, `reload`. Every one wraps a timer
teardown, a setter or a fetch. **Not one is a boolean gate — the escape is
real and is not live.**

*(A MINOR against the door, named because it is the door's own composition
list: it publishes the right total, 13, but breaks it down as `stop` ×6 —
that sums to 12. There are **seven** `stop` sites: `Dispatch.tsx:156`,
`CaseRoom.tsx:406`, `CaseRoom.tsx:699`, `Quarantine.tsx:167`,
`ConsoleShell.tsx:331`, `Holds.tsx:182`, `Escalations.tsx:156`.)*

### 2 · The availability derivation — TIGHTENED TO THE LEG THAT ACTUALLY CARRIES IT

The door was right twice and this hand publishes both corrections.

**The `gates` job has FIVE steps, not four.** Driven off the SEALED
`ai-code-gates.yml` (`gates:` at line 40, `name: shard ${{ matrix.shard }} of
6`), steps at lines **48, 51, 55, 74, 92**:

| step | what it does |
|---|---|
| 1 `actions/checkout@v4` | the repo |
| 2 `actions/setup-python@v5` | Python 3.12 |
| 3 `Install toolchain` | pip-installs five Python packages |
| 4 **`The matrix must be exactly the partition width`** | **the step every account of this job omitted** — a pure shell `if [ "$JOB_TOTAL" != "$SPINE_SHARDS" ]`; **installs nothing** |
| 5 `Run the oracle` | `python evals/run_evals.py` |

**LEG 2 ALONE BINDS, and the file now argues only that.** `typescript`
(`^5.9.0`) **IS a declared devDependency** — `web/package.json:25` — so the
"undeclared package" leg dissolves under a one-line substitution
(`ts.createSourceFile` is a parser already in the manifest) and has been
**dropped from the shipped note**. What remains is not avoidable:

- `setup-node`, `npm ci` and `working-directory` appear **nowhere** in the
  `gates` job's five steps (the console's separate `web-tests` job has all
  three — `actions/setup-node@v4` at line 113);
- `web/.gitignore:1` is `node_modules/`;
- `git ls-files web/node_modules` returns **0**.

So **no parser — babel *or* the declared `typescript` — is on disk when this
shard runs.** Three blockers presented as independent were one blocker and two
restatements; the conclusion is unchanged and now rests on what carries it.

**"Skip-if-absent = F62" — CONFIRMED, and the in-house precedent is cited in
the file.** In the `gates` job the parser is absent on **every** run, so a
skip-if-absent guard skips **always**. `test_section22_seal.py:43-44`, on its
own T6, already ruled this exact shape: *"a test here could only skip, and **a
skip that always skips is the silent pass this whole repair exists to
kill**."* The other branch, fail-if-absent, is not F62 — it is a permanent red,
which is an outage, not a guard.

### 3 · The census over all of `web/src` — RE-DRIVEN, unchanged

Through the module's own `blocks`/`arming_edges`/`_parse`/`_disjuncts`:

| | |
|---|---|
| files walked (`.ts`/`.tsx` under `web/src`) | **26** |
| arming edges | **31** |
| distinct atoms in the whole console | **12** |
| atoms touching `hasVisibleCharacter` | **3** — `(reason)`, `(assignee)`, `(card)` |
| of those, the BARE call | **3 of 3** |
| tracked `.ts`/`.tsx` repo-wide | **28** |

**There is not one wrapped gate atom in the entire console.** This is the
figure the founder menu below leans on, and it depends on no construction.

---

## PART THREE — THE FALSE SENTENCES. ALL THREE ARE ANSWERED.

### 1 · The row's `blocks()`-going-blind sentence — **OUT OF THE SHIPPED FILE**

*"`blocks()` going blind reds this row rather than emptying it. There is
nothing left to be short of."* It left with the row. **Verified that nothing
else repeats it**: `grep` for *"going blind"* and *"short of"* across the
subject returns exactly one surviving hit, line 932, inside the **sibling act
row's** docstring — where the species table in Part One shows it is TRUE.

### 2 · *"The two red the same inputs — measured, not hoped"* — **FALSE, and re-driven here**

Driven on this hand's own instrument, one expression settles it. A control
armed on the bare gate **and** on `Boolean(gate)` — provably gated, by an atom
this guard can read:

```
(hasVisibleCharacter(reason) && Boolean(hasVisibleCharacter(reason))) && !sending

  R0  — the shipped rule                        PASS
  R3  — fail-closed `ungated`, the fork (B)     PASS
  the REMOVED row                               RED   <-- strictly more
```

**Zero shapes go the other way**, and the reason the predecessor could not see
it is confirmed: on a population where every conjunction carries **at most
one** gate-bearing atom, R3 and the row are indistinguishable **by
construction** — this hand re-drove that too, and on its own 11-shape lawful
set R3 and the removed row red **the same five**. A population blind to the
difference cannot measure the difference.

### 3 · *"R0 escapes GREEN 14/14"* — **SEVERE, and the corrected figure is 11**

Driven over the FILE's own disclosed set, all fifteen entries:

| rule | escapes still GREEN |
|---|---|
| **R0 — shipped** | **11 of 15 entries** — equivalently **11 of 14 single expressions** |
| the removed row | 0 of 14 |

The `|` rule already reds four entries (`useMemo(||)`, `Boolean(||)`, the
arrow indirection, `draft | gate`), so R0 can never green 14 of 14 on any
reading of the denominator. **The row's own column (0) was right; the R0
column was not.**

**And the 15-vs-14 ambiguity the door named is now reconciled without moving a
number.** Entry 5 (`const check = () => …|| draft; const ready = check()`) is
a **two-statement construction**, not an expression — which is why the note's
sentence says "the 14 above" over a list of fifteen. It is also one the `|`
rule reds anyway, so the numerator is **11 either way**.

### 4 · MODERATE — the lawful cost was a closed accounting of an open class

The shipped file said the row *"reds the lawful wrappers (`useMemo`,
`Boolean(`, `=== true`)"*. Driven on an 11-shape lawful set, it reds **5**:
those three plus **`gate !== false`** and **`(hasVisibleCharacter(reason) as
boolean)`**. **3 of 8 was wrong; 5 of 11 is what this hand measures** — and
the true class is *every expression whose tight text is not character-identical
to the bare gate*, which is open. The parenthetical read as its complete
membership, which is the sentence-shape this very file **struck** on
2026-08-30. **The sentence is gone with the row.**

**The trade on this tree is still ZERO.** Measured over all **28** tracked
`.ts`/`.tsx`: `useMemo` **0**, `Boolean(` **0**, `=== true` **0**,
`!== false` **0**, `as boolean` **0**, `!!` **0**.

### 5 · MODERATE — the third named cut is WITHDRAWN

The predecessor claimed three cuts, the third being *"this hand's own row
docstring cut from 43 lines to 28 (−15)."* **This hand withdraws it.** The
shipped row docstring was **31** lines, not 28; the "43" is a draft that
exists in no artifact this hand can reach; and a reduction of one's own
unshipped material is **not a removal from the file**. **A cut you cannot show
is not a cut.** The +53 was +14 net comment lines plus 39 lines of wholly new
docstring.

---

## PART FOUR — WHAT THE OTHER RECORDS OWE. NAMED, NEVER EDITED.

All four records in the tree are dirty, not landed. **Not one byte of any of
them was touched by this hand.**

**`door-the-reason-guard-fail-closed-2026-08-31.md` owes two things**, and the
door that refused this hand's predecessor confirmed both on its own instrument:

1. **A withdrawal of *"DRIVEN CLOSED"*.** Its shadowing closure —
   *"the same parser that opens the hole closes it"* — is not closed.
   `path.scope.getBinding` returns a binding for an **import**, and **28 of 28**
   references to `Boolean`/`useMemo`/`useCallback`/`hasVisibleCharacter` in
   `web/src` are `kind: module`. So *binding ⇒ shadowed* reds **28 of 28
   honest references in the tree it was written for**. The ceiling's *naming*
   is owed nothing; the word CLOSED is.
2. **Naming import-source resolution as a third step.** Refining by `kind`
   fixes the honest React import and opens a false GREEN on the
   imported-from-elsewhere attack. **Only resolving the import source
   separates all five cases**, and its record names that step neither as done
   nor as owed.
3. **Its headline is NOT overturned** and this hand does not touch it: a real
   parse does close the class.

**`maker-the-reason-guard-the-census-row-2026-08-31.md`** — this hand's own
predecessor — **owes the three corrections in Part Three** (the 14/14, the
3-of-8, the unshowable cut) and the withdrawal of *"it reds the same inputs a
fork would."* Its measurement half is not in question and this hand re-drove
it and confirms it.

**`maker-the-reason-guard-fail-closed-2026-08-31.md`** carries the
predecessor's already-published corrections against it; nothing new is owed
from this round.

---

## PART FIVE — IS THERE A LAWFUL VERSION? ONE PARAGRAPH, AND IT IS NOT BUILT.

**No — and the reason is a derivation, not a preference.** The row's silence
defect is repairable in four lines. Its superset defect is not, because the
repair *is* option (B). The narrowest fix to the superset is *"red only when
NO certified atom is bare"* — and that rule collapses **exactly** into
fail-closed `ungated`: a conjunction with a bare positive atom certifies under
both; a conjunction whose only certified atoms are non-bare reds under both; a
conjunction with no certified atom is already red under R0. **The only version
of this row that is not a strict superset of (B) IS (B).** There is no middle
to take, which is a stronger statement than "the middle was not a maker's to
take," and it is the one thing this hand would add to the door's ruling. **It
is not built, and this hand recommends nothing.**

---

## PART SIX — THE CHANGED MENU. COSTS IN DRIVEN NUMBERS. NO RECOMMENDATION.

A real parse **closes the class** and **cannot run in this CI**. Three
options, each priced, **none taken**:

### (i) Declare the house rule and let `ungated` fail closed

- **Cost on this tree today: ZERO.** All **3** gate-bearing atoms across the
  **31** arming edges in **26** files are the bare call, **3 of 3**. Every
  shape it reds occurs **0** times across all **28** tracked `.ts`/`.tsx`.
- **Cost on the lawful class: 5 of an 11-shape lawful set** — `useMemo(gate
  && !sending)`, `Boolean(gate)`, `gate === true`, `gate !== false`,
  `(gate as boolean)` — and that class is **open**, not closed at five.
- **What it buys: 11 of the 15 disclosed escapes stop being green**, the
  always-armed `useCallback` included.
- **What it costs in kind:** the accusation it prints on a lawful `useMemo` —
  *"your control is not gated"* — is **false about working code**.
- **Not a maker's**: it changes what the guard certifies.

### (ii) Put node into the Python shard so a real parse can run

- **Cost: an edit to a §22 SEALED file.** `.github/workflows/ai-code-gates.yml`
  (sha `8212386c…`) gains `setup-node` + `npm ci`: its `gates` job goes from
  **5 steps to 7**, and because the matrix is **6 legs wide**, `npm ci` runs
  **6 times per CI run**, not once. `web/node_modules` is gitignored with **0**
  tracked files, so nothing is cached in from the checkout.
- **What it buys:** the door drove R5real green on **0 of 14** escapes and red
  on **1 of 11** lawful shapes (`gate !== false`).
- **What it does NOT buy: the shadowing ceiling is still open.** *binding ⇒
  shadowed* reds **28 of 28** honest references in `web/src`, and
  import-source resolution — the only step that separates all five cases — is
  built by nobody.
- **The cheaper shape of the same option, which needs no seal broken:** the
  console's `web-tests` job **already** runs `actions/setup-node@v4` + `npm ci`
  + vitest with a parser present. A JS-side guard needs no bridge, no new job,
  and no edit to the sealed workflow — but it is a different module.

### (iii) Accept today's ceiling with the escapes disclosed

- **Cost: 11 of the 15 disclosed entries stay GREEN under R0** — including the
  fourteenth, which arms a control **ALWAYS**, and two that arm it **precisely
  while the reason is invisible**.
- **Live cost today: ZERO occurrences.** Nothing in the console writes one.
- **What it costs in kind:** the file's disclosure is the only thing standing
  between those 11 shapes and a green build, and a disclosure is not a guard.
- **This is the status quo**, and it is what the tree ships as of this record.

---

## THE CLOSE

Subject at close: **`Ran 22 tests in 34.518s` · `OK` · exit 0.**
**Shard 6 in full, all 18 modules, ONE serial invocation,
`SPINE_TEST_WORKER=118`: `Ran 312 tests in 354.682s` · `OK` · exit 0.**

Twelve §22 sentinels plus all of `sheets/` sha'd at open and at close —
**`diff` EMPTY, byte-identical.** `.pyc`: **207 at open, 207 at close.** HEAD
`83f603d` at both ends. `spine-the62` read once, never touched.

Subject sha at close:
`eb2e8aafe56b17a1375198462c89906c0478c3c36b162fe6e3d1c4d31a5632fd`.

### GROWTH ACCOUNTING

**Baseline sha of the subject, recorded:**
`f4340618ee5296fe4a55a2bf191b4675266e6bee33bfffbb0046843e68e2f604`
(`packages/spine/tests/test_reason_visible.py`, HEAD `83f603d`).
Round-open sha (the state this hand inherited): `17bf87054346ec1b…`.

Instrument: `ast` for docstrings, `tokenize` for comments, a blank line inside
a docstring counted as prose. **It reproduces the baseline figures both
predecessors and the door published — 798 / 673 / 1.1857 — to the last
decimal**, which is why it is the instrument used.

| | prose | code | total | ratio | share |
|---|---|---|---|---|---|
| **baseline** (`f434061…`) | 798 | 673 | 1579 | 1.1857 | 54.25% |
| round-open (`17bf870…`) | 851 | 721 | 1685 | 1.1803 | 54.13% |
| **close** (`eb2e8aa…`) | **796** | **673** | **1577** | **1.1828** | **54.19%** |
| **delta vs BASELINE** | **−2** | **0** | **−2** | −0.0029 | −0.06pp |
| delta vs round-open | **−55** | **−48** | −108 | +0.0025 | +0.06pp |

**PROSE FELL against the baseline, and CODE IS EXACTLY BASELINE.** This is a
net deletion by the only measure that cannot be dressed up: the file is
**smaller in absolute lines than the file this round started from, and smaller
in prose than the file the round before it started from.**

**What was added and what paid for it, stated plainly.** Added to the ceiling
note: the fourteenth escape (6 lines) and the availability derivation (8
lines). Paid for by: the removed row's two false paragraphs, the
class-is-closed paragraph, the babel leg that `typescript` dissolved, and
compression of the restored baseline paragraphs from 27 lines to 26. **Net −2.**
The ratio also falls, but the ratio is not the claim — **the absolute prose
count is, and it is down.**

---

## WHAT THIS HAND COULD NOT FULLY DERIVE

1. **CI behaviour is read from the workflow file, not observed.** No CI run
   was triggered. Every availability finding is read off
   `ai-code-gates.yml`, `web/package.json`, `web/.gitignore` and
   `git ls-files` — files in the tree, sha'd and quoted. **What is NOT derived
   is whether a runner image's preinstalled node would matter**; it cannot,
   because `web/node_modules` is absent regardless.

2. **The 15-entry escape set and the 11-shape lawful set are CONSTRUCTIONS.**
   The escape set is the file's own disclosed list, read off the ceiling note;
   the lawful set is this hand's. **No population drawn from this tree can be
   otherwise, because the tree holds exactly one gate spelling.** The figures
   that depend on no construction — 26 · 31 · 12 · 3 · 3-of-3 · 28 · 0
   occurrences — are the ones the menu in Part Six leans on.

3. **The door's 410-expression / 32-only-row / 0-only-R3 corpus was NOT
   reproduced.** This hand drove the superset direction on **one** expression
   and on an 11-shape lawful set, both of which reproduce the door's
   *direction* and its *five* lawful reds exactly. **The magnitude 32 is
   inherited, not re-measured.** It did not need to be: one case where R0
   passes, (B) passes and the row reds is sufficient to establish a strict
   superset, and that case is driven here.

4. **`R5real`'s accuracy figures (0 of 14 escapes, 1 of 11 lawful) are
   INHERITED from the door.** This hand ran no parser: the availability
   derivation retires the rule for this module before its accuracy matters,
   and building a babel instrument to price a rule that cannot ship here would
   have been the round's second unearned artifact.

5. **The species drive re-executes the act row's own source with its floor
   textually removed.** That is a faithful copy of the shipped row minus one
   block, not the shipped row itself — the standard confound risk of source
   surgery. It is guarded by the CONTROL line (both columns PASS with nothing
   stubbed) and by the two sabotages that red in BOTH columns, which show the
   copy still carries its inner assertions. **A copy that had silently broken
   would have shown PASS on all six.**

6. **Whether the 5 lawful shapes stay at zero occurrences is not derivable.**
   That they occur zero times today is measured across all 28 tracked files.

7. **`Dispatch.tsx:547` was not re-chased.** Settled on three independent
   grounds by an earlier door. Inherited.

8. **`acting_panels() -> []` silences the act row too**, and its guard lives in
   `test_console_design.py`, a different module. `acting_panels()` returns a
   hard-coded frozenset, so the stub is not a reachable edit — **named as a
   shared ceiling, inherited from the door, not re-driven here.**
