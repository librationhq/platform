# MAKER REPORT 4427: item 1 (F-010 (A)) brought onto post-P0 `main`

Maker: worker 4427, Claude Opus 5.5. Container `spine-intake-test-pg-4427`, port 9928
(`5501 + 4427`, `packages/spine/tests/db_util.py:24-26`). Branch
`claude/item1-on-main-4427`, worktree
`/Users/deepankerseth/Work/.libration-platform-worktrees/item1-4427`.
I made this change. I judge none of it; a separate door will.

## 1. The tip

    $ git -C …/claude-continuation-20260923 fetch origin main
    $ git -C …/claude-continuation-20260923 rev-parse origin/main
    555d21e45d93a373c92f6ebf99b384982c6759fc

That is the expected tip (P0 merged, #177): `555d21e4 shred: a model's paraphrase gets a
home a shred can reach`. The worktree was cut from it with
`git worktree add -b claude/item1-on-main-4427 …/item1-4427 origin/main`.

## 2. The package's account, in two sentences

The package is `…/libration-campaign/build/item1/pkg-on-p0/` (seven files) and its account
is `MAKER-REPORT-ON-P0.md`. In the account's words: `route_card` gains
`issue_class_run`, and the elevated-refusal, Assignment and unresolved-exception payloads
each seal `"issue_class"` and `"issue_class_run"`. `override` seals neither. The pipeline
stops throwing the run ids away (`"runs": runs` on both `_run_pass` returns; the walk
passes `issue_class_run=result["runs"]["u2"]`). When there is no ratification,
`attest_verification` falls back to the newest routing seal, selecting on
`payload->>'issue_class' IS NOT NULL`, and records `leaf_source`. A ratification always
wins, and a card with neither a ratified nor a routed leaf is still refused. The account
also names its limits: its 3.12 leg did not run, and it left two points open for the
founder (§9 there): the ratification read has no `IS NOT NULL` filter, and whether
`class_selected` should point at the routing seal.

## 3. The bases, named

- **P0-base.** The account names its base as B = `92c19335` plus `build/p0/pkg/`'s ten
  files. B's commit (`0812964c…`) was made in a throwaway clone and does not exist in this
  repository (`git cat-file -t 0812964c…` gives "could not get object info"). I therefore
  took P0-base per file:
  - For the six files P0 did not touch, P0-base is `92c19335`. For all six,
    `git diff --stat eb18e29 origin/main -- <six paths>` prints nothing, so `eb18e29`
    (item 1's original base), `92c19335` and `origin/main` are the same bytes.
  - For `understand/pipeline.py`, P0-base is P0's version. Today
    `build/p0/pkg/packages/spine/understand/pipeline.py` matches `origin/main`'s copy
    under `cmp`, and `92c19335 → origin/main` for this file is `+13 −5` in two hunks,
    the same `+13 −5` the account records for P0's edit at B.
- **Commits on `main` since `92c19335` that touch the seven paths**, from
  `git log 92c19335..origin/main -- <path>`: only `555d21e4` (P0), and only on
  `understand/pipeline.py`. The other six paths have no commit in that range.
- **The package carries no migration.** It has seven files, all under
  `packages/spine/`, with nothing under `db/`. None of the seven is in `SEALED`
  (`tools/session.py:108-121`).

## 4. Per file, the three-way difference

In the tables, `+/−` counts come from `diff -u` and `git diff --numstat`. Hunk headers
use `origin/main`'s line numbers.

### 4.1 `packages/spine/route/apply.py`

- Package vs `main`: 5 hunks, **+47 −1**.
  - `@@ -286,11 +286,37` +27 −1
  - `@@ -321,6 +347,8` +2
  - `@@ -342,6 +370,8` +2
  - `@@ -375,6 +405,8` +2
  - `@@ -399,6 +431,20` +14
- Package vs P0-base (`92c19335`): the same 5 hunks, +47 −1. `main` equals P0-base for
  this file.
- P0 under it: nothing.
- Reconciled by hand: nothing.

### 4.2 `packages/spine/walk.py`

- Package vs `main`: 2 hunks, **+23 −2**.
  - `@@ -42,7 +42,9` +3 −1
  - `@@ -110,10 +112,29` +20 −1
- Package vs P0-base: identical to the above.
- P0 under it: nothing.
- Reconciled by hand: nothing.

### 4.3 `packages/spine/verification.py`

- Package vs `main`: 7 hunks, **+108 −10**.
  - `@@ -84,7 +84,7` +1 −1
  - `@@ -92,8 +92,46` +39 −1
  - `@@ -116,7 +154,7` +1 −1
  - `@@ -124,7 +162,19` +12
  - `@@ -135,8 +185,9` +3 −2
  - `@@ -198,13 +249,51` +43 −5
  - `@@ -222,6 +311,15` +9
- Package vs P0-base: identical to the above.
- P0 under it: nothing.
- Reconciled by hand: nothing.

### 4.4 `packages/spine/understand/pipeline.py`, the one shared file

- **Package vs `main`: 6 hunks, +27 −11.**
  - `@@ -1541,6 +1541,15` +9
  - `@@ -1643,15 +1652,16` +6 −5
  - `@@ -1810,7 +1820,7` +1 −1
  - `@@ -1866,15 +1876,21` +9 −3
  - `@@ -1893,7 +1909,7` +1 −1
  - `@@ -1901,7 +1917,7` +1 −1
- **Package vs pre-P0 `92c19335`: 8 hunks, +40 −16.** That is item 1's +27 −11 plus
  P0's +13 −5.
- **Package vs P0-base (P0's version, which is `main`'s copy): 6 hunks, +27 −11.** These
  are exactly item 1's hunks.
- **What P0 changed under it** (`git diff 92c19335 origin/main`): 2 hunks, +13 −5, both
  in docstrings. They are `@@ -914,9 +914,14 @@ def
  _the_graph_release_must_be_the_one_in_force` and `@@ -1098,8 +1103,11 @@ def
  _an_identifier_must_be_on_the_list`. The package's copy already carries both
  byte-for-byte: pkg-on-p0 vs the original `pkg/` differs by exactly 2 hunks.
- **Proof that the package adds nothing beyond item 1 on top of `main`:**
  1. I built item 1's own diff (`git show eb18e29:<path>` → `build/item1/pkg/<path>`).
  2. I applied it with `git apply -v` to a scratch copy of `origin/main`'s file:

         Hunk #1 succeeded at 1541 (offset 8 lines).
         Hunk #2 succeeded at 1652 (offset 8 lines).
         Hunk #3 succeeded at 1820 (offset 8 lines).
         Hunk #4 succeeded at 1876 (offset 8 lines).
         Hunk #5 succeeded at 1909 (offset 8 lines).
         Hunk #6 succeeded at 1917 (offset 8 lines).
         Applied patch packages/spine/understand/pipeline.py cleanly.

  3. The result matches the package's `pipeline.py` under `cmp`. The constant offset
     of +8 is P0's net of 13 − 5.
- Reconciled by hand: nothing.

### 4.5 `packages/spine/tests/test_route.py`

- Package vs `main`: 1 hunk, `@@ -742,6 +742,95` **+89 −0**.
- Package vs P0-base: identical.
- P0 under it: nothing.
- Reconciled by hand: nothing.

### 4.6 `packages/spine/tests/test_verification.py`

- Package vs `main`: 4 hunks, **+260 −3**.
  - `@@ -73,7 +73,8` +2 −1
  - `@@ -203,6 +204,57` +51
  - `@@ -418,9 +470,18` +11 −2
  - `@@ -511,6 +572,202` +196
- Package vs P0-base: identical.
- P0 under it: nothing.
- Reconciled by hand: nothing.

### 4.7 `packages/spine/tests/test_walk_front.py`

- Package vs `main`: 1 hunk, `@@ -248,6 +248,59` **+53 −0**.
- Package vs P0-base: identical.
- P0 under it: nothing.
- Reconciled by hand: nothing.

**Reconciliations by hand: none, in all seven files.** `main` has not moved under the
package on any line. The one commit since the package's base that touches these paths is
P0, and the package already contains P0's bytes for that file. Each file was applied with
`cp pkg-on-p0/<path> <path>`, and I checked the copy with `cmp` afterwards.

## 5. Files changed, after

`git diff --numstat` against `555d21e4`, the file's line count (`wc -l`), and the first 16
hex digits of its sha256 (`shasum -a 256`):

| path | + | − | lines | sha256/16 |
|---|---|---|---|---|
| `packages/spine/route/apply.py` | 47 | 1 | 471 | `37fda8fee22207f1` |
| `packages/spine/walk.py` | 23 | 2 | 230 | `a3a2302da83f292a` |
| `packages/spine/verification.py` | 108 | 10 | 362 | `b91e1026fdef3056` |
| `packages/spine/understand/pipeline.py` | 27 | 11 | 2074 | `cd2045df7ef0b831` |
| `packages/spine/tests/test_route.py` | 89 | 0 | 836 | `4a81fad2dcc8931d` |
| `packages/spine/tests/test_verification.py` | 260 | 3 | 774 | `8b6a230310fe7071` |
| `packages/spine/tests/test_walk_front.py` | 53 | 0 | 306 | `b90bde51f1a3bd11` |
| **total (code)** | **607** | **27** | | |

All seven digests equal the pkg-on-p0 digests in the account's §7. This report is the
eighth path in the commit. It cannot carry its own digest.

## 6. Commands run, with their verbatim results

The interpreter was `python3 -V` → `Python 3.14.3`, with psycopg 3.3.4. Every command
ran from the worktree root, one module per process. Logs are in my scratchpad and are
not committed.

    $ SPINE_TEST_WORKER=4427 python3 -m unittest -v packages.spine.tests.test_route
    Ran 29 tests in 45.114s
    OK                                   (rc=0)

    $ SPINE_TEST_WORKER=4427 python3 -m unittest -v packages.spine.tests.test_walk_front
    Ran 5 tests in 16.772s
    OK                                   (rc=0)

    $ SPINE_TEST_WORKER=4427 python3 -m unittest -v packages.spine.tests.test_verification
    Ran 14 tests in 16.125s
    OK                                   (rc=0)

Across the three logs, 0 test lines have a status other than `ok`. The six tests the
account names as item 1's additions all ran and reported `ok`, and so did the one test
it tightened:

- `test_ALL_THREE_branches_SEAL_the_leaf_and_the_run_OVERRIDE_NEITHER`
- `test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF`
- `test_a_MACHINE_ROUTED_card_attests_on_the_leaf_it_was_ROUTED_ON`
- `test_an_EXCEPTED_then_OVERRIDDEN_card_reads_the_EXCEPTION_leaf`
- `test_a_RATIFICATION_ALWAYS_WINS_over_a_ROUTED_leaf_BOTH_ORDERS`
- `test_a_PRE_ARC_routing_seal_carries_NO_leaf_and_is_still_REFUSED`
- the tightened `test_UNKNOWN_cannot_inherit_a_class_and_neither_can_an_UNRATIFIED_card`

I ran `test_verification` last because its `tearDownClass` calls `db_util.stop_db()`
(`test_verification.py:141`). `test_route` and `test_walk_front` do not call it.

## 7. The container's fate

- Before the runs, `docker ps -a --filter name=spine-intake-test-pg-4427` printed a
  header only.
- After `test_verification`'s teardown, the same command printed a header only, so the
  container was already gone.
- `docker rm -f -v` was not needed, and I did not run it.
- I inspected, stopped and removed no other container.

## 8. What I did NOT do, and why

- **I did not run modules beyond the three the package touches.** The brief scoped the
  run to them. The account's wider 80-module closure, including P0's five modules and
  every importer of `pipeline.py`, `walk.py`, `verification.py` and `route/apply.py`,
  was not re-run on this tree. Whether it is green here is not established by me.
- **I did not run a Python 3.12 leg.** Only `python3` (3.14.3) ran. CI pins 3.12, so this
  is not a CI green.
- **I did not run the oracle, `scripts/land.sh`, `crucible/boot.sh`,
  `test_fictional_register.py`, `evals/run_evals.py` or `evals/statespec_shards.py`.**
  All are forbidden by the brief.
- **I added, weakened, skipped and deleted no test.** No reconciliation needed one.
- **I added no migration.** The package has none, and 0125 is the orchestrator's number.
- **I opened no PR, did not merge, and did not push to `main`.** I did not force-push.
- **I edited nothing sealed.** I opened no walled path, and I wrote nothing under
  `…/libration-campaign/`.
- **I did not review or judge the change.** Maker is not checker. The account's two
  open founder points (§2 above) are carried as they stand. I neither acted on them nor
  assessed them.
- **About the trailer:** `exchange/RULINGS_2026-09-24.md`, named in the Landing-Basis
  trailer, is not on `origin/main` (`git ls-tree origin/main` prints nothing for it). I
  carry the trailer verbatim as the brief gave it.

## 9. Revert

On this work branch, the single commit sits directly on `555d21e4`:

    git revert --no-edit <the commit>        # or, code only:
    git checkout 555d21e45d93a373c92f6ebf99b384982c6759fc -- packages/spine/route/apply.py packages/spine/walk.py packages/spine/verification.py packages/spine/understand/pipeline.py packages/spine/tests/test_route.py packages/spine/tests/test_verification.py packages/spine/tests/test_walk_front.py

To discard the work branch entirely:

    git push origin --delete claude/item1-on-main-4427

## 10. The branch sha pushed

A commit cannot contain its own sha, so the committed copy of this report cannot name
it. Read it with:

    git rev-parse origin/claude/item1-on-main-4427

The parent is `555d21e45d93a373c92f6ebf99b384982c6759fc`. The pushed sha is appended
below, outside the commit, once the push has returned.
