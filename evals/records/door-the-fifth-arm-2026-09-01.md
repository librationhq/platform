# DOOR — THE FIFTH ARM

**Subject:** `packages/spine/tests/test_fictional_register.py`
**Maker record under review:** `evals/records/maker-the-fifth-arm-2026-09-01.md`
**Raised by:** `evals/records/audit-the-ledger-2026-09-01.md` (its MEDIUM-1, and its
finding 2 among the items the brief did not list).

**VERDICT: CONFIRM. NO FATAL IS OPEN.** The cure is real, the two blind spots are
closed, and the derivation does the thing it was built to do — I drove the
sixth-arm case both ways and it reds naming the arm. **Seven graded findings
below, none fatal**: four are prose in the record that does not re-derive, one is
a mis-priced ceiling, one is an over-stated sweep, and one is a standing item the
record does not name. The shipped file is not wrong anywhere I could reach it.

---

## HYGIENE

`SPINE_TEST_WORKER=131` on every drive, never unset, never another number.
**`statespec_shards.run_shard()` was never called** — membership came from
`discover()` / `partition()`, audited with `check_complete()` (`[]`, 0 missing),
and I ran the modules myself. `docker info` first (server 29.7.2). Exactly one
container was created, `spine-intake-test-pg-131`, my own, and the suite disposed
it at teardown — **the container list at close is identical to the list at open,
13 containers, same names and same statuses.** **`spine-the62` was never named to
any command** and is untouched at `Exited (255) 14 hours ago`, exactly as I found
it; the eleven other agents' containers were not touched either. Every fixture and driver lives outside the repo, in scratch. Interpreter
CPython 3.14.3. All digests in this record are **HEX**.

**Main:** `904775a19b8d5e4df95d60048dc576bdb96f9bd1`.
**Subject sha256, open AND close:** `7a46f58a22cc842a4853d82d3127c10df6b4b3a02cb29989d73d2800c678e043`
— the ordered close value, matched at both ends. The pre-edit source recovered
from `904775a` shas to `8ea1b15bf9302231c712bf0606f60025ce6b25d59263bbb5af583b7974f8a7b8`,
the ordered open value.
**§22 seal at open and at close: `✓ intact (5 blocks)`**; vision, contract and
floors pins intact, canonical set all present (`evals/check_pins.py`). `sheets/`
never opened; the real `.env`/`.envrc` never opened; no key and no matched value
printed anywhere in this record.
**Tree at close is byte-identical to tree at open**: `git status --porcelain`
returns the same two lines it returned at open — `M` the subject, `??` the maker
record. **I wrote exactly one new file: this one.** Every mutation in this record
was applied to a loaded module's globals in memory and restored in a `finally`;
the subject on disk was never edited.

---

## 0. THE KILL — WHAT I WAS ASKED TO VERIFY SPECIFICALLY

The maker was killed mid-round by a transport error during closing verification
and reports nothing was half-applied. **The claim holds.** I looked for the three
named shapes:

- **A row written but never exercised.** `_CLOSES` holds 15 rows; I drove all 15
  through the shipped predicate. Both new rows have a driven reachable failing
  input — row 14 reds under strip `cases` and under total descent removal, row 15
  reds under the depth cap, under total descent removal, and under strip `body`.
  **No orphan row.**
- **A constant introduced and unused.** An orphan sweep over every module-level
  constant returns zero never-read names; `_ARMS` and `_GROUPS` are read 3 times
  each, and I confirmed the walker resolves both **at call time** by rebinding
  them and watching the descent change. **No unused constant.**
- **A docstring changed without its check.** `_module_scope`'s docstring lost its
  typed compound list and gained the property plus a pointer; the pointer's
  referents are driven. One comment claim in the rewritten `_CLOSES` header has
  no driver — see finding 7 — but it is pre-existing prose re-asserted, not a
  check the kill dropped.

Both tests green, the module green, the gate green, and the file's own name
closures are **identical** before and after the edit. Nothing is half-applied.

---

## 1. CHARGE ONE — THE STRIP TABLE. ALL EIGHT CELLS REPRODUCE.

I did not reuse the maker's instrument. I wrote my own walker and **proved it
node-identical to the shipped one** — same node types, line numbers and column
offsets — across 17 sources (the pre-edit file, the on-disk file, and all 15
probe sources), against both the pre-edit and post-edit definitions. Then I
stripped it, one arm at a time, and drove all 13 pre-edit rows.

| strip of `_module_scope` | rows RED of 13 | row(s) |
|---|---|---|
| **`cases`** | **0** | — |
| **recursion capped at depth 1** | **0** | — |
| `handlers` | 1 | 11 `except` |
| `body` | 1 | 10 `if` body |
| `orelse` | 1 | 13 `else` |
| `finalbody` | 1 | 12 `finally` |
| descent removed entirely | 4 | 10, 11, 12, 13 |
| nothing stripped | 0 | — |

**Cell for cell, this is the maker's table.** The three controls the audit never
reported — `body`, `orelse`, `finalbody` — each bite exactly one row, and each
bites a *different* row. **The table is sharp on four of five arms and blind on
the fifth**, and blind on depth. Confirmed.

The same eight strips against the shipped 15 rows: `cases` → **1** (row 14),
depth cap → **1** (row 15), `handlers` → 1, `body` → **2** (rows 10 *and* 15),
`orelse` → 1, `finalbody` → 1, descent removed → **6**, nothing → 0. **Both blind
spots are closed**, and the `body` cell reading 2 corroborates the maker's own
disclosure that row 15's `body` red is redundancy with row 10, not isolation.

## 2. CHARGE TWO — THE CONFOUND. RE-DERIVED, INCLUDING BOTH REPO-WIDE SWEEPS.

The tail of the same test calls `_name_closure` with `src=None`, against the
file's own source, so a strip could red it with no row involved. I drove the
**whole method** under both strips, against the on-disk source *and* against the
pre-edit source: rows red 0, subject closure non-empty, witness closure
non-empty, intersection `[]`. **The whole method is GREEN under both strips.**
The strip was invisible to the entire test, not merely to the row table.

The census explains it, and I built my own AST scan rather than reusing the
maker's method:

- **Zero `ast.Match` nodes anywhere in the subject**, pre-edit and post-edit.
- Module scope, pre-edit: **26 nodes at depth 0 plus exactly one `Expr` at depth
  1** (`unittest.main()` inside `if __name__`). Exactly as reported.
- **Repo-wide, 212 tracked `.py` files, 0 unparsed: zero module-level `match`
  statements.**
- **Repo-wide: exactly one file nesting module scope to depth ≥ 2** —
  `packages/spine/proof/tsa.py`, and it is at depth **3**. Max-depth histogram:
  85 files at 0, 126 at 1, 1 at 3, **none at exactly 2**.

**FINDING 1 (MINOR) — a count in the record that has already drifted.** §1 reads,
present tense, *"its module scope **is** 26 nodes at depth 0"*. That is true of
the pre-edit file and **false of the shipped one, which is 28** — `_ARMS` and
`_GROUPS` are two new module-level statements. The conclusion is untouched (zero
depth-≥2 nodes either way, so the confound is settled in both), but this is a
typed count in prose that no longer matches the code beside it, written in the
record whose whole subject is that species.

## 3. CHARGE THREE — THE SPECIES MATRIX. NINE VERDICTS RIGHT, TWO MECHANISMS WRONG.

I drove the **real two tests**, not a reimplementation, by rebinding the loaded
module's globals and running `unittest`, restoring in a `finally` each time.

| mutation | rows test | derivation test | which assertion actually fired |
|---|---|---|---|
| nothing | GREEN | GREEN | — |
| strip `cases` | RED | **RED** | **second floor**, not `arm='cases'` |
| strip `handlers` | RED | **RED** | **second floor**, not `arm='handlers'` |
| cap recursion at depth 1 | RED | RED | second floor |
| delete the new `match` row | GREEN | **RED** | **arm loop, naming `cases`** |
| delete the new two-deep row | GREEN | GREEN | — (the disclosed ceiling) |
| add a sixth arm nothing exercises | GREEN | **RED** | **arm loop, naming the arm** |
| empty the arm list | RED | RED | outer floor |
| corrupt one row's expectation | RED | RED | second floor |

**Every GREEN/RED verdict in the maker's table reproduces.** Two mechanism labels
do not.

**THE SIXTH-ARM CELL — THE WHOLE POINT — WORKS, AND WORKS BOTH WAYS.** With an
inert name added to `_ARMS`, and again with it added to `_GROUPS`, the rows test
stays GREEN and the derivation reds with the arm's own spelling interpolated into
the message: *"NO ROW OF `_CLOSES` DIES WITHOUT THE `_SIXTH_ARM_NOTHING_EXERCISES`
ARM of `_module_scope`."* A sixth arm reds the suite the day it is typed, and the
red says which arm. **This is the claim the round exists to buy, and it is real.**

**BOTH FLOORS DRIVE TO REAL REDS**, with their own messages — outer: *"() is not
true : `_module_scope` descends NOTHING"*; second: *"Lists differ: ['a plain
module-level `X = Y`'] != []"*. Neither is a reasoned red.

**And I asked the harder question the charge implies — is each floor
load-bearing?** A floor that reds is not the same as a floor whose absence lets
something pass.

- **Second floor: load-bearing, driven.** Corrupt one row and neuter only that
  assertion → the derivation test goes **GREEN**. Without it, an already-red
  table makes every arm below "die" for a reason that is not the arm, and the
  test passes on nothing. The floor is the only thing standing there.
- **Outer floor: load-bearing — but the maker's chosen mutation does not show
  it.** Emptying `_ARMS`/`_GROUPS` also blinds the walker, so with the outer
  floor neutered the **second** floor catches it and the test still reds. To
  isolate the outer floor I decoupled the two: restore the walker to its pre-edit
  hardcoded form *and* empty the constants. Now the rows test is GREEN, the
  second floor is GREEN, the loop runs zero times, and — **outer floor present →
  RED; outer floor removed → GREEN.** The floor is real. I closed this leg; the
  record's cell does not.

**FINDING 2 (MINOR) — two cells name the wrong assertion.** The record attributes
strip `cases` to `arm='cases'` and strip `handlers` to `arm='handlers'`. Both
actually red at the **second floor**: the mutation reds its row *unstripped*, so
`assertEqual(reds(), [])` fires before the arm loop is entered and the subTest
never runs. The verdict is right and the diagnosis a reader gets is still correct
— the message names the exact row — but the mechanism as written is not what
happens.

**FINDING 3 (MINOR) — "empty the arm list → outer floor" does not isolate the
floor.** As above. The floor is genuinely load-bearing; the record's evidence for
it is not sufficient, and I supplied the case that is.

*Incidental, outside the charge: `_ARMS` is not validated against real `ast` node
fields. My first attempt used `type_comment` as the fake sixth arm — a real AST
attribute holding a `str`/`None` — and the walker raised rather than redding
cleanly. That is my instrument error, not a defect in the cure; it is recorded
only because a future hand adding a bogus arm name may meet an exception instead
of a message.*

## 4. CHARGE FOUR — "NEWLY REDS ZERO". CONFIRMED, AND THE CONSTRUCTION HOLDS.

Both runs reproduce exactly: **`pii-lint` verbatim (`run_evals.py:145`) — Ran 22
· OK**; **`test_suite_integrity` — Ran 6 · OK**.

**But the by-construction argument is the part that binds every future round, and
I verified it structurally rather than by the two runs.** I enumerated every
`_name_closure` call site in the file from the AST: **six calls, and every one of
them is either handed a string** (`src` at `:842-843`, `_PROBE % binding` at
`:886-887`) **or called with `src=None`** (`:849-850`), which reads `__file__` —
the file itself, never a row. A `_CLOSES` row is only ever interpolated into
`_PROBE` and passed as source text. **It is structurally incapable of scanning a
landed record or a shipped file.** The claim is correct, and correct for the
stated reason.

The only remaining path is the added **bytes** being scanned by the register
tests. Measured: the file's own closures are **identical** pre and post —
subject `['ROOT', '_SKIP_SUFFIX', '_VENDOR', '_scannable', '_trees', 'pathlib']`,
witness `['_WITNESS_ROOT', '_WITNESS_SKIP', '_WITNESS_VENDOR']`, shared `[]`. The
added bytes move nothing.

**No pin asserts this module's test count**, verified four ways: no `.py` outside
the file reads `_CLOSES`, `_ARMS` or `_GROUPS`; `evals/check_pins.py` has no
reference to the module and no count; `test_suite_integrity`'s floors are
`> 10` files and `> 100` tests, not per-module; `run_evals.py:145` and
`3_Engineering.md:1108` name the module in a command with no number.

**Newly reddened by this change: 0. Confirmed.**

## 5. CHARGE FIVE — THE CEILING. HONESTLY SCOPED. **MIS-PRICED.**

Deleting the two-compounds-deep row is silent — both tests stay GREEN. Confirmed.

**I measured the full protection map, which the record states as a principle but
does not quantify.** Deleting each row in turn:

- **Protected (derivation REDs): 4 of 15** — row 11 `handlers`, row 12
  `finalbody`, row 13 `orelse`, row 14 `cases`.
- **Silent: 11 of 15** — rows 1–10 and row 15.

The rule is exact and matches the maker's account: the derivation protects a row
**iff it is the sole witness for an arm.** Rows 10 and 15 are mutually redundant
for `body`, so neither is protected; rows 1–9 are shape rows, and shape is not an
arm. The record's sentence *"the derivation covers arm coverage, not row
coverage"* entails all of this correctly. The extent is mine.

**FINDING 4 (MEDIUM) — the stated price is false, and false in the direction that
excuses the work.** The record says closing the ceiling *"would mean stripping
the recursion, which means writing the walker a second time — this file's own
cardinal sin."* **It does not.** `_module_scope` resolves its own recursive call
from module globals — the *same* mechanism the new arm test already exploits for
`_ARMS`/`_GROUPS`. Rebinding that one global with an eight-line wrapper that
delegates the first entry to the shipped walker and flattens every entry below it
caps the descent at depth 1 **with no second walker anywhere**. Driven: the rows
test reds, and **exactly one row reds — row 15** — with nothing else disturbed.
That is the size of the arm loop the maker did ship. The maker also *used* a depth
cap to produce its own §1 table, so the instrument was already in its hand.

**MY RULING: this is not the F62 species.** F62's sin was that silence and
success were indistinguishable **at run time, today**. Here they are not: cap the
recursion and row 15 reds, loudly and by name. What is unguarded is row 15's
*future deletion* — a hole one level up, disclosed in the **shipped file** under
**THE CEILING**, in the docstring of the very test a hand would be reading before
editing the table. That is honest scoping, not a label on a defect. **But the
price attached to it is wrong**, and a wrong price on a cheap cure is how a
ceiling becomes permanent. The ceiling should stand as disclosed; its stated cost
should not.

## 6. CHARGE SIX — THE MANIFEST ANSWER. FIRST HALF EXACT. SECOND HALF OVER-STATED.

**The five-`get_docstring` enumeration is complete and exact.** I built my own —
an AST scan for the call across all 212 tracked `.py` files, plus an independent
`git grep` as a second oracle. **Both return exactly five call sites, at exactly
the cited locations**: `test_criteria_expand.py:702,772`,
`test_tenancy_guard.py:138,232,701`. I read all five: each builds a
`docstrings`/`docs` set over `Module`/`ClassDef`/`FunctionDef`/`AsyncFunctionDef`
and **subtracts** it from a SQL-or-literal scan. ***"They read prose in order to
ignore it"* is precisely right.**

**And the narrow claim holds: nothing in this repository could have caught THIS
drift.** No lint configuration exists at all — no `pyproject.toml`, `ruff.toml`,
`.flake8`, `setup.cfg`, `tox.ini` or `.pre-commit-config.yaml`; `.git/hooks` holds
only samples; the two `.claude` hooks are session guards. Nothing anywhere reads
`test_fictional_register.py`'s prose.

**FINDING 5 (MINOR) — but the enumeration is by API, and the inference drawn from
it is wider than the evidence.** The record generalises to *"There is no gate,
test, or hook that compares a prose count to the code beside it."* There is one,
and it does not call `ast.get_docstring`. `packages/spine/tests/test_tranche_stop_law.py`
reads docstrings through a hand-rolled span walk (`_strip_docstrings`, `:377-400`)
and `cls.doc = cls.runner_src.split('"""', 2)[1]` (`:409-410`). Then
`test_the_DIFFERENCE_SET_is_what_the_pin_says` (`:443`) **derives** `missing` from
the runner's docstring-stripped **code** and pins it to a typed set, and
`test_the_SCOPE_paragraph_NAMES_every_class_the_runner_lacks` (`:448`) requires
the **prose paragraph** to name every member of it. **That is a two-stage
prose-against-code check, shipped, in this repository, today.** It could not have
caught this drift — it reads only `run_tranche`'s source — but the *shape* the
record presents as absent from the tree is present one file over. **This cuts in
the cure's favour and is worth the founder having: the derivation is house idiom
with a working precedent, not an invention.**

**FINDING 6 (MEDIUM) — the agreement observation is half right, and its stronger
form is false.** *"The over-claim and the omission agreed with each other"* is a
fair account of why nobody **noticed**. *"Only reading all three together exposes
it"* is not true. The manifest sentence against the walker is a **two**-artifact
comparison and it exposes the drift on its own: the comment names four arms while
the line below enumerates five attribute names, with `cases` visibly among them.
**And that is exactly how the audit that ordered this round found it** —
`audit-the-ledger-2026-09-01.md`'s finding 2 leads with the manifest-versus-walker
comparison and only *then* adds the docstring as corroboration. The counter-example
to "only all three together" is the document that raised the item. The agreement
is a true claim about attention; it is a false claim about exposability.

**THE CURE RULING: CORRECT, AND I ENDORSE IT ON MY OWN DRIVES.** A row asserting
*"there are five arms"* would be the same typed number one level down, needing an
edit the day a sixth arm lands — the exact maintenance that just failed. Deletion
alone removes today's false claim and leaves tomorrow's hole. Deriving makes the
arm list one object the walker reads and the test drives, so **no count is
written and none can be wrong**; I drove the sixth-arm case against both `_ARMS`
and `_GROUPS` and it reds naming the arm. **Deleting the prose count as the
consequence of the cure rather than as the cure is the right ordering**, and it
is the move `_CLOSES` had already made for `_name_closure`'s shapes, applied to
the one sentence it had missed.

## 7. CHARGE SEVEN — RUNS AND GROWTH.

**Runs, serial, worker 131, on the tree carrying this record's subject:**

| what | result |
|---|---|
| `packages.spine.tests.test_fictional_register` | **Ran 8 · OK** (3.2 s) |
| `pii-lint` verbatim, `run_evals.py:145` | **Ran 22 · OK** (17.6 s) |
| `packages.spine.tests.test_suite_integrity` | **Ran 6 · OK** (13.9 s) |
| **shard 1 of 6**, 19 modules, membership from `partition()` | **Ran 283 · OK** (273.0 s) |

`discover()` → 109 modules; `partition(…, 6)` → 19/18/18/18/18/18;
`check_complete()` → `[]`. **Shard 1's membership matches the maker's list name
for name.** The subject's method count derives from the AST as **7 pre-edit → 8
post-edit**, the single new method being
`test_every_ARM_of_the_walker_has_a_ROW_THAT_DIES_WITHOUT_IT`.

**Growth `82+ / 16−`, one file: exact.** On my own splitter — comments by prefix,
docstrings by AST span — **added: 22 comment + 15 docstring + 40 code + 5 blank;
removed: 11 comment + 5 code.**

- **Prose cut 1 — the header, 12 lines → 10.** Confirmed.
- **Prose cut 2 — the six-item typed compound list in `_module_scope`'s
  docstring**, replaced by the property and a pointer. Confirmed: every one of
  `if`, `try`, `for`, `while`, `with`, `match` is gone from that docstring.
- **Prose added only around checks that did not exist before: true in net,
  marginally false line by line.** `_module_scope`'s docstring — existing code —
  is net **+1** (3 removed, 4 added). Against the header's net −2, prose around
  pre-existing code is net **−1**. Every other added line sits on a new row, a new
  constant, or the new test.

**FINDING 7a (MINOR) — "verbatim" is false.** The struck material — *"Of the seven
strips that existed before this round, SIX walked past the two-shape probe"* —
appears **nowhere in the new file**. I searched the whole source, not just
`_name_closure`'s docstring. What stands there is the same **fact** in different
and fuller words: *"six of seven passed"*, naming all six strips and the one that
reddened. **The de-duplication claim is substantively true and the file is better
for it; the word "verbatim" is wrong.**

**FINDING 7b (MINOR) — "every count and arm name it used to carry was cut" is
false.** Token by token, old header against new: **cut** — `body`, `orelse`,
`finalbody`, "12", "seven", "SIX"; **retained** — **`handlers`**, "four"
(struck-through), "13"; **added** — `cases`, "FIVE", "0 of 13", "red 1", "red 4".
The true and weaker statement is that the header no longer carries a *live
prescriptive* arm list or strip count — the survivors sit in struck-through or
past-tense narrative about the pre-edit file. **I re-derived all three surviving
measurements against the pre-edit source at `8ea1b15b…` and all three are
CORRECT** (`cases` → 0 of 13, `handlers` → 1, descent → 4). They are frozen facts
about a superseded state — the file's own "number that does not rot" idiom — so
they are lawful prose. The record's sentence simply claims more than it did.

---

## 8. THE STANDING ITEM THE RECORD DOES NOT NAME

**FINDING 8 (MINOR, pre-existing, out of scope — named, not ruled on).** The
`_CLOSES` header the maker **rewrote this round** still asserts, as a live
property: *"every row RED for at least one one-line strip of `_name_closure`"*.
**No test drives that.** The file ships eight tests
(`…email…`, `…telephone…`, `…TELEPHONE_pattern_is_not_vacuous`,
`…does_not_cry_wolf`, `…REACHES_EVERY_FILE…`, `…WITNESS_SHARES_NO_NAME…`, the new
arm test, `…PLANTED_violation…`) and **none of them strips `_name_closure`'s own
capabilities** — `Assign`, `AnnAssign`, `AugAssign`, tuple targets, chained
targets, the RHS walk, `ClassDef` tracking, transitivity. Every occurrence of
"strip" in the file is prose. The protection map is the evidence: **rows 1–9 are
all silently deletable.**

This is the same species the round cured for arms, still standing for shapes: a
coverage property asserted in a comment beside a table, driven by hand and by
nothing else. It is **not** newly introduced and it was **not** in MEDIUM-1's
scope — the round bought the two rows and the manifest, and it delivered both.
The maker carried its sibling forward (the `_reads` locals-subtraction strips, the
audit's finding 7) and did not carry this one. **It is the natural next round: the
arm derivation's exact shape, applied to `_name_closure`'s capabilities.**

---

## 9. EVERY CLAIM I COULD NOT FULLY DERIVE

- **The shard's "before" figure of 282 is derived, not run.** I ran shard 1 once,
  at this tip: **283 · OK**. Since `git status` shows the subject as the only
  modified file in the shard and its method count moves 7 → 8, 282 is entailed —
  but I did not revert the tree and re-run to observe it, and I will not claim a
  run I did not make.
- **The maker's `SPINE_TEST_WORKER=129` and its 294.6 s shard timing** are its
  own hygiene; I drove on 131 and cannot attest to its worker discipline beyond
  the fact that the artifact it left is the one it said it left.
- **The binding-form walker's price** (the audit's finding 5) was not re-derived —
  the maker did not carry it, per the audit's own warning, and neither do I.
- **The `_reads` locals-subtraction strips** (the audit's finding 7) remain
  unwitnessed and out of scope; I did not drive them.
- **Finding 8 is named, not adjudicated.** I measured that no test drives the
  `_name_closure` strip claim and that rows 1–9 are silently deletable. Whether
  that is worth a round is a scoping call, not a door's.

---

## 10. WHAT IS SAFE TO PUT IN FRONT OF THE FOUNDER

**Safe, and load-bearing:**

- **The fifth arm is closed and the closure is derived, not typed.** A sixth arm
  reds the suite the day it is written, and the red names the arm. I drove it.
- **Both blind spots the audit found are gone**: strip `cases` now reds row 14;
  cap the recursion and row 15 reds. Zero of thirteen became one of fifteen in
  both cells.
- **Both floors under the derivation are real**, and I drove each to a RED and
  then removed each to confirm its absence lets something through.
- **Nothing was newly reddened, by construction and by measurement**, and the
  construction is sound: a row is a source string handed to a function, never a
  scan of the tree. **This is the file every agent runs against its own records,
  and that answer is safe to rely on.**
- **The gate is green**: `pii-lint` Ran 22 · OK, shard 1 Ran 283 · OK, §22 seal
  intact at open and close.

**Safe, but should be said plainly:**

- **The ceiling is real, disclosed in the shipped file, and cheaper to close than
  the record says.** Eight lines, no second walker. If the founder wants the
  ceiling closed, it is not the round the record implies it is.
- **Four small prose claims in the maker record do not re-derive** — a module-scope
  count of 26 that is now 28, two mis-named assertion mechanisms, a "verbatim"
  that is not verbatim, and an "every count was cut" where `handlers` and two
  numbers survived. **None of them makes the shipped file wrong.** They matter
  because this is the record of a round about prose that drifted from code, and a
  door that let them pass would be repeating the finding.

**NO FATAL IS OPEN.** The artifact is unchanged at close, at sha256
`7a46f58a22cc842a4853d82d3127c10df6b4b3a02cb29989d73d2800c678e043`.

**A finding is not a ruling.** Finding 4's price, finding 6's scope, and finding
8's next round are measurements and an argument; what to do about any of them is
a **FORK for the founder**, not this door's call.
