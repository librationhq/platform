*Saved verbatim by the orchestrating hand from worker 4938's third SubagentHandback message, round 3 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:53 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `699abca71` over `d5aad2b51`, tree clean, numstat 2/1 on the one file, the diff three docstring lines, AST inventory equal (55 tests; the multiset of assert calls unchanged, 291 by the hand's count and 290 by the doors').*

MAKER 4938, round 3 (docstring wording only). Not pushed. The tree is clean (`git status --porcelain` printed 0 lines).

**Commit:** `699abca7169ebe7df6edd474a5818f09c3d550ed` on top of `d5aad2b51`.
- **This commit:** `2	1	packages/spine/tests/test_corpus.py`, and only in the docstring. The one removed line is `at worst it restores the local red over nested worktrees.**`. The two added lines read `at worst it restores the old walk's local reds (nested` / `worktrees and ignored files).**`.
- **Against `a2eed0dfb`:** `159	1`.

**AST check against `d5aad2b51`:** 55 → 55 tests, 290 → 290 assertions, 0 changed, 0 added.

**Module:** `Ran 55 tests in 25.844s` · `OK`, exit 0, on worker 4938. The container count was 0 before and after.

**Re-drafted entry:**

> ## 32 · 2026-10-11 — the stale-claim guard's tree walk reads what a clone holds, never a nested worktree (rulings 64 and 89)
> - **What changed:** `packages/spine/tests/test_corpus.py` (+159 −1 over `97fc8131`, `d5aad2b5` and `699abca7`). The guard's walk changes from `root.rglob("*")` to `_tree_files(root)`, which runs `git ls-files -z --cached --others --exclude-standard` with no inherited `GIT_*`. The listing is trusted only when `git rev-parse --show-toplevel` is `root`; otherwise the old walk is used. The guard's assertions and messages are unchanged. Two witnesses.
> - **Why:** session worktrees nested at `.claude/worktrees/<name>/` were swept. CI was green, but every local gate was red. The `GIT_*` problem was met before: F43 (`evals/records/door-the-census-tooth-cure-three-2026-08-30.md:28`) and `crucible/boot.sh:45`.
> - **Refusal that found it:** the hand's R-2 gate run 1, `scripts/land.sh` in the main checkout, RED, 2026-10-11.
> - **Control:** each witness was red before its cure and green after. Assertions went from 286 to 290; none were removed or changed.
> - **Disclosed ceiling:** the fallback is silent and only ever wider. At worst it restores the old walk's local reds (nested worktrees and ignored files).
> - **Doors:** door 4940 (ruling 64(b), bypass) signed SAFE on `97fc8131` with A1–A4. A1–A3 were cured in `d5aad2b5`; A4 needed no cure. Door 4939 (ordinary) signed SAFE on `97fc8131` and on `d5aad2b5`. Door 4940 signed SAFE on `d5aad2b5`.
> - **Revert:** `git revert 699abca7 d5aad2b5 97fc8131`. No data and no migration.

**Revert line:** `git revert 699abca7169ebe7df6edd474a5818f09c3d550ed d5aad2b51cf88efb1348b8ea8ba15223356dc6c7 97fc81312c24b344aed1dfd5fc2d5ff43c76394d`
