# MAKER — THE FIFTH ARM

**Subject:** `packages/spine/tests/test_fictional_register.py`
**Baseline:** main `904775a19b8d5e4df95d60048dc576bdb96f9bd1`, tree clean, zero open PRs.
**Worker:** `SPINE_TEST_WORKER=129` throughout. `run_shard()` never called; shard
membership from `discover()`/`partition()`, audited with `check_complete()` (0 missing),
modules run by hand. Interpreter: CPython 3.14.3.
**Subject sha256 (HEX):** open `8ea1b15bf9302231c712bf0606f60025ce6b25d59263bbb5af583b7974f8a7b8`
→ close `7a46f58a22cc842a4853d82d3127c10df6b4b3a02cb29989d73d2800c678e043`.
All digests in this record are HEX.

---

## 1. THE DERIVATION — RE-DRIVEN, NOT RELAYED

`_module_scope` descends **five** arms: `body`, `orelse`, `finalbody` (statement
lists) and `handlers`, `cases` (groups with a `.body`). Each was stripped at
runtime, one at a time, and all 13 rows of `_CLOSES` driven against the strip.

| strip of `_module_scope` | rows RED of 13 | row(s) |
|---|---|---|
| **`cases`** | **0** | — |
| **recursion capped at depth 1** | **0** | — |
| `handlers` *(control)* | 1 | 11 `except` |
| `body` *(control)* | 1 | 10 `if` body |
| `orelse` *(control)* | 1 | 13 `else` |
| `finalbody` *(control)* | 1 | 12 `finally` |
| descent removed entirely *(control)* | 4 | 10, 11, 12, 13 |
| nothing stripped | 0 | — |

**Every leg of the relayed claim reproduces.** The controls bite exactly as
reported, and the two extra controls I added (`body`, `orelse`, `finalbody`)
show the table is sharp on four of five arms and blind on the fifth.

**Confound check — the leg the row table alone cannot settle.** The same test
also calls `_name_closure` with `src=None`, against this file's own source. If
the shipped file used `match` or nested two compounds deep, the strips would red
the tail even with no row. Driven: under both strips the **whole test method is
GREEN**, and the census explains why — this file holds **zero `ast.Match` nodes
anywhere**, and its module scope is 26 nodes at depth 0 plus exactly one `Expr`
at depth 1 (`unittest.main()` inside `if __name__`). Repo-wide: **zero
module-level `match` statements in any file**, and **exactly one file** with
module-scope nesting at depth ≥ 2 — `packages/spine/proof/tsa.py:140-156`, which
binds `tsq` and `tsr` three compounds deep inside `if __name__` / `with` / `for`.

**ONE LEG IS NARROWER THAN STATED, and it is named rather than glossed.** The
docstring's claim on the two capabilities is not symmetric. `match` is claimed
**explicitly** — the word is in the sentence. The recursion is claimed only
**structurally**, by `yield from _module_scope(...)`; the words *nested*, *depth*
and *any level* appear nowhere in it. "A docstring claims both capabilities" is
true of `match` and true of the recursion only in the sense that the code
recurses. The manifest over-claim is exact as reported: `:371-372` read *"each of
the four arms of `_module_scope` (`body`, `orelse`, `finalbody`, `handlers`)"*
beside a walker descending five.

## 2. WHAT A NEW ROW WOULD RED — MEASURED, ZERO

A `_CLOSES` row is a **source string handed to `_name_closure`**, never a scan of
the tree, so a row cannot red a landed record or a shipped file by construction.
The only path by which this edit touches the repo is that the added **bytes** are
themselves scanned by the register tests. Measured after the edit:

- `pii-lint` gate verbatim (`run_evals.py:145`) — **Ran 22 · OK**
- `test_suite_integrity` — **Ran 6 · OK** (the new method collects, is unique,
  is reachable, is not skipped, and touches no database)
- No pin anywhere in the repo asserts this module's test count; `run_evals.py:145`
  runs it and asserts no number.

**Newly reddened by this change: 0.**

## 3. THE CURE

**Two rows, each with a driven reachable failing input.**

- *a binding inside a `match` CASE* — GREEN unstripped; **RED only** under strip
  `cases` and under total descent removal. GREEN under `handlers`, `body`,
  `orelse`, `finalbody`, and under the depth cap. It isolates the fifth arm.
- *a binding TWO compounds deep* — GREEN unstripped; **RED only** under the depth
  cap, under total descent removal, and under strip `body`. The `body` red is not
  a confound: a two-`if` nest uses `body` at both levels, and row 10 already
  covers `body` at depth 1. This row is **the only one that separates depth 1
  from depth 2**, which is the property it exists for.

**And the manifest is DERIVED, not retyped — this is the third row's replacement.**
The arms are now one object, `_ARMS`/`_GROUPS`, which `_module_scope` reads; a new
test, `test_every_ARM_of_the_walker_has_a_ROW_THAT_DIES_WITHOUT_IT`, drives every
element and requires at least one row to die without it. Nothing names an arm in
prose any more. Driven:

| mutation | rows test | derivation test |
|---|---|---|
| nothing | GREEN | GREEN |
| strip `cases` | RED | RED (`arm='cases'`) |
| strip `handlers` | RED | RED (`arm='handlers'`) |
| cap recursion at depth 1 | RED | RED (second floor) |
| delete the new `match` row | GREEN | **RED** |
| delete the new two-deep row | GREEN | **GREEN — see §4** |
| add a sixth arm nothing exercises | — | **RED**, naming the arm |
| empty the arm list | RED | RED (outer floor) |
| corrupt one row's expectation | RED | RED (second floor) |

**THE FLOORS, AND WHY THERE ARE TWO.** The outer half is `assertTrue(arms)`: an
empty arm list runs the loop zero times and passes green on nothing. The second
is `assertEqual(reds(), [])` **before** any strip: a table that is already red
makes every arm below "die" for a reason that has nothing to do with the arm, and
that silence is indistinguishable from success. Both were driven to a RED.

## 4. EVERY CLAIM I COULD NOT FULLY DERIVE, AND THE CEILING

- **Deleting the two-compounds-deep row is silent.** Both tests stay GREEN. The
  derivation covers **arm** coverage, not **row** coverage, and depth is not an
  arm. Rows 10 and 15 are mutually redundant for the `body` arm, so neither is
  individually protected. Closing it would mean stripping the recursion, which
  means writing the walker a second time — this file's own cardinal sin. Named in
  the new docstring under **THE CEILING**, not fixed.
- **The `_reads` locals-subtraction strips remain unwitnessed** by the now-15
  rows (the audit's finding 7). Out of this round's scope; still open.
- **I did not re-derive the binding-form walker's price** (the audit's finding 5,
  *"17 instances across 212 files"*), per the audit's own warning that it
  re-derives to 3 instances in 2 files. Not carried.
- The docstring's claim on the recursion is structural, not verbal — see §1.

## 5. GROWTH ACCOUNTING

`82 insertions(+), 16 deletions(-)` before the one-character line trim; one file
touched, one file created (this record).

- **Prose CUT:** 12 comment lines at `:363-374` → 10. The struck material —
  *"Of the seven strips that existed before this round, SIX walked past the
  two-shape probe"* — is not lost: it stands verbatim in `_name_closure`'s
  docstring, so this is a de-duplication, not a deletion.
- **Prose CUT:** the six-item typed list `if`/`try`/`for`/`while`/`with`/`match`
  in `_module_scope`'s docstring, replaced by the property (*at any depth*) and a
  pointer to `_ARMS`/`_GROUPS`. One declaration fewer.
- **Prose ADDED:** 4 comment lines above `_ARMS`, 8 comment lines beside the two
  new rows, an 11-line docstring and 4 comment lines on the new test.
- **Code ADDED:** 2 constants, 2 rows, 1 test method (26 statements). The walker
  itself is unchanged in line count and in behaviour.
- Net: prose grew. It grew **only around checks that did not exist before**, and
  every count and arm name it used to carry was cut.

## 6. RUNS — SERIAL, WORKER 129

| what | before | after |
|---|---|---|
| `packages.spine.tests.test_fictional_register` | **Ran 7 · OK** | **Ran 8 · OK** |
| shard **1 of 6** (19 modules, membership from `partition()`) | **Ran 282 · OK** (294.6 s) | see below |

Shard 1 membership: `test_confession`, `test_api`, `test_cascade_cancel`,
`test_console_approve`, `test_console_instruction`, `test_console_quarantine`,
`test_criteria_dedupe`, `test_fictional_register`, `test_human_act_actor`,
`test_member_surface_floor`, `test_notify_compose`, `test_pii`,
`test_proof_verify`, `test_reassess`, `test_schema_immutability`, `test_session`,
`test_suite_integrity`, `test_triage`, `test_walking_skeleton`.

## 7. THE QUESTION: WOULD ANYTHING HAVE CAUGHT THE DRIFT?

**No. Nothing in this repository could have caught it, and I looked.** There is no
gate, test, or hook that compares a prose count to the code beside it. The only
five uses of `ast.get_docstring` in the tree (`test_criteria_expand.py:702,772`,
`test_tenancy_guard.py:138,232,701`) all *subtract* docstrings from a scan — they
read prose in order to ignore it. `test_suite_integrity` checks the shape of the
suite, never the truth of a comment. `run_evals.py`'s `GATE_CHECKS` has no lint
row and no repo-wide style config exists.

**Why nothing caught it by eye either, which is the more interesting half:** the
over-claim and the omission *agreed with each other*. The docstring claimed
`match`; the manifest omitted `cases`. A reader checking either one against the
walker alone finds a consistent story — the arm list matches four visible arms,
the docstring matches a walker that handles `match`. Only reading all three
together exposes it, and nothing ever did.

**The right cure is a derivation, and the count is deleted as its consequence.**
Not a row: a row asserting "there are five arms" is the same typed number one
level down, and would need editing the day a sixth arm lands — the exact
maintenance that failed. Not deletion alone: cutting the sentence removes today's
false claim and leaves tomorrow's hole, and this hole has a recurrence rate of one
for one — arm five was added with no row and a stale count. Deriving it makes the
arm list a single object the walker reads and the test drives, so the count cannot
be wrong because **no count is written**, and a sixth arm reds the suite the day
it is typed. The prose count is then deleted not as the cure but as what the cure
makes unnecessary — which is the same move `_CLOSES` already made for
`_name_closure`'s shapes, applied to the one sentence it had missed.
