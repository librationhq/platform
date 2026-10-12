*Saved verbatim by the orchestrating hand from worker 4938's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:40 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

MAKER 4938, ROUND 2 REPORT: corpus sweep cure. Local only, not pushed.

**Commit.** `d5aad2b51cf88efb1348b8ea8ba15223356dc6c7` on `claude/corpus-sweep-4938`, on top of `97fc81312`. Afterwards `git status --porcelain` printed 0 lines.
- numstat for this commit: `100	22	packages/spine/tests/test_corpus.py`
- numstat against base `a2eed0dfb`: `158	1	packages/spine/tests/test_corpus.py`
- The file is now 3224 lines, sha256 `b11f772f2cbdcf8f`.

**What changed.**
- **A1:** `_tree_files` now runs git with every `GIT_*` variable stripped from the environment, as the door wrote it. It trusts the listing only when `git rev-parse --show-toplevel`, run with the same env and cwd, resolves to the same path as `root`. In every other case it returns `root.rglob("*")`.
- **A2:** the docstring now says "The fallback is silent and only ever wider; at worst it restores the local red over nested worktrees." It cites F43 at `evals/records/door-the-census-tooth-cure-three-2026-08-30.md:28` and `crucible/boot.sh:45`; I checked both lines say what the door said.
- **A3:** the fixture's git calls now go through a new `_fixture_git` helper, which also drops inherited `GIT_*`. The round-1 witness now uses it; its assertions did not change.

**One difference from your wording.** In case 1 the tree is itself a repository, so the cured walk returns git's correct listing of `root`, not the `rglob` fallback. The witness therefore asserts, in both cases, that every file the old walk reads outside `.git/` is walked. Case 2 does fall back to the old walk itself.

**Witness red/green.** The new witness is `test_the_TREE_WALK_trusts_git_only_for_the_TREE_s_OWN_root`, with one subTest per case. It ran together with the round-1 witness.
- RED on `97fc81312`'s helper:
  - `FAIL: … (case='a stray GIT_DIR')` / `AssertionError: Lists differ: [] != ['ignored-but-tracked.md']`
  - `FAIL: … (case='a copy inside another repository')` / `AssertionError: Lists differ: [] != ['docs/a.md']`
  - `Ran 2 tests in 0.256s` · `FAILED (failures=2)`, exit 1. Both failures were in the new witness; the round-1 witness passed.
- GREEN after the cure, whole class `TheLiveSeamRefusesHonestly`: `Ran 6 tests in 0.687s` · `OK`, exit 0.
- On this worktree the cured walk uses git's listing (it returned a `list` of 1798 entries), not the fallback.

**Module and suite integrity.**
- `SPINE_TEST_WORKER=4938 … python3 -P -m unittest packages.spine.tests.test_corpus`: `Ran 55 tests in 25.070s` · `OK`, exit 0. Container `spine-intake-test-pg-4938` was gone afterwards (`grep -c` gave 0).
- `packages.spine.tests.test_suite_integrity`: `Ran 6 tests in 34.443s` · `OK`, exit 0.

**AST inventory.**
- Against `a2eed0dfb`: tests 53 → 55, none removed. Assertions 286 → 290. Base assertions missing or changed: **0**.
- Against `97fc81312`: tests 54 → 55. Assertions 289 → 290, with 0 missing or changed. The one added assertion is in the new witness.

**Re-drafted `CHECKER_CHANGES.md` entry** (the hand assigns the number; 32 is next):

> ## 32 · 2026-10-11 — the stale-claim guard's tree walk reads what a clone holds, never a nested worktree (rulings 64 and 89)
> - **What changed:** `packages/spine/tests/test_corpus.py` (+158 −1 over `97fc8131` and `d5aad2b5`). `test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`'s walk moves from `root.rglob("*")` to `_tree_files(root)`, which is `git ls-files -z --cached --others --exclude-standard`. It runs with no inherited `GIT_*`, and the listing is trusted only when `git rev-parse --show-toplevel` is `root`; otherwise it returns the old walk. The guard's assertions and messages are byte-unchanged. Two witnesses: a planted nested worktree, and door 4940's stray-`GIT_DIR` and copy-inside-a-parent cases.
> - **Why:** from the main checkout the walk swept session worktrees nested at `.claude/worktrees/<name>/` and found the retired claim in other sessions' files. A clean clone has none, so CI was green and every local gate was red. The `GIT_*` class was met before (F43, `evals/records/door-the-census-tooth-cure-three-2026-08-30.md:28`; `crucible/boot.sh:45`).
> - **The refusal that found it:** the hand's R-2 gate run 1, `scripts/land.sh` in the main checkout, oracle RED, 2026-10-11.
> - **Control:** each witness was red before its cure and green after. AST: 286 → 290 assertions, 0 removed or changed.
> - **Disclosed ceiling:** the fallback is silent and only ever wider; at worst it restores the local red over nested worktrees.
> - **Doors:** door 4940 (ruling 64(b), bypass) signed SAFE on `97fc8131` with A1–A3, cured in `d5aad2b5`. Owed: an ordinary door, and a re-door on `d5aad2b5`.
> - **Revert:** `git revert d5aad2b5 97fc8131`, newest first. No data, no migration.

**Revert line:** `git revert d5aad2b51cf88efb1348b8ea8ba15223356dc6c7 97fc81312c24b344aed1dfd5fc2d5ff43c76394d`
