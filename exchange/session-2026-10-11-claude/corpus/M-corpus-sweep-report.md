*Saved verbatim by the orchestrating hand from worker 4938's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:24 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

MAKER 4938 REPORT: test_corpus tree-walk cure (ruling 64). Local only. Not pushed.

**Base and commit.** Built on `main` `a2eed0dfb`, in worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/corpus-sweep-4938`, on branch `claude/corpus-sweep-4938`. The commit is `97fc81312c24b344aed1dfd5fc2d5ff43c76394d`. Not pushed, as the brief said. The message ends with the unbroken `Claude-Session:` / `Co-Authored-By:` paragraph. `git status --porcelain` printed 0 lines afterwards.
- numstat: `80	1	packages/spine/tests/test_corpus.py`. The file is now 3146 lines, sha256 `5f5758a2a09bfea2`.

**The sweeps in the module.** `grep -n "rglob\|os.walk"` at the base found two:
1. `:2932` (now `:2956`) is `root.rglob("*")` in `test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`, with `root = parents[3]`, the repository root. This is the defect, and the cure covers it.
2. `:3054` (now `:3133`) is `root.rglob("*.py")` in `test_the_STRUCTURAL_prompt_shape…`, with `root = parents[1]`, which is `packages/spine` and not the repository root. It cannot reach `.claude/worktrees/`, so it is not the same kind of sweep, and I left it unchanged.

There is no `os.walk` in the module.

**Design choice.** The new walk is `_tree_files(root)` = `git ls-files -z --cached --others --exclude-standard`. That is the tracked files plus untracked files git does not ignore.
- **Why not a filesystem walk:** the docstring says "So the check is over the TREE, not over the file that was fixed". The tree is the repository's content, so a filesystem sweep is not the design.
- **Why include untracked-not-ignored files:** the old walk caught a new, not-yet-added file carrying the stale sentence. Tracked-only would weaken the guard locally beyond the defect.
- **Why it never reads a nested worktree:** the main checkout's `.git/info/exclude` holds `.claude/worktrees/`, so they are ignored. Even without that entry, git lists a nested worktree as one directory entry, which the loop's existing `is_file()` skips. I probed this in a scratch repo: the output was `.claude/worktrees/planted/`, `plain/new.md`, `a.txt`.
- **Fallback:** with no git binary (`OSError`) or a root that is not a repository (`CalledProcessError`), it returns the old `root.rglob("*")`. That walk is only ever wider, so the fallback can red a nested worktree again but never hide a tracked file. It carries a `ponytail:` comment.
- Results are de-duplicated with `set`, for unmerged entries.
- The loop line is the only line removed from the module. Every assertion and message is byte-unchanged.
- On this worktree both walks read 1795 text files (I measured both). The guard's floor is 300.

**Witness.** `test_the_TREE_WALK_reads_what_a_CLONE_holds_never_a_NESTED_WORKTREE`, at `:3001`. It builds a scratch git repo with user and system git config isolated, a fictional `witness@example.edu` identity, and a real `git worktree add .claude/worktrees/planted`. The planted `fix_plan.md` holds the stale guard's own source, so it carries both retired claims without typing them a third time; typing them would trip the sentinel count. It asserts the planted path is not walked, and that `tracked.md` and `untracked.md` are walked.
- RED: with the helper still `return root.rglob("*")`: `AssertionError: '.claude/worktrees/planted/fix_plan.md' unexpectedly found in {…}` · `Ran 1 test in 0.138s` · `FAILED (failures=1)`, exit 1.
- GREEN: after the git walk, the whole class `TheLiveSeamRefusesHonestly`: `Ran 5 tests in 0.578s` · `OK`, exit 0.
- The guard still bites untracked files: I planted an untracked `zz-sabotage-4938.md` in the worktree, and the stale guard gave `AssertionError: Lists differ: [] != ['zz-sabotage-4938.md']` · `FAILED (failures=1)`. The file was then removed.

**Module and suite integrity.**
- `SPINE_TEST_WORKER=4938 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.test_corpus` gave `Ran 54 tests in 25.352s` · `OK` · exit=0. It ran 11:21:27–11:21:53 IST, Python 3.14.3; CI uses 3.12 and was not run.
  - The brief named no container, so I used `spine-intake-test-pg-4938` on port 10439, checked free beforehand. Afterwards `docker ps -a | grep -c` gave 0. Volumes were not checked.
  - The module took 25 s here, not the ~540 s budgeted from the gate's shard.
- `packages.spine.tests.test_suite_integrity` gave `Ran 6 tests in 35.944s` · `OK`, exit 0.
- No SQL changed, so the tenancy guard was not owed.

**AST inventory** (every `assert*`/`fail*` call inside each test, compared base against tip by `ast.unparse`):
- Tests: 53 before, 54 after. One added (the witness), none removed.
- Assertion calls: 286 before, 289 after.
- Base assertions missing or changed at the tip: **0**.
- Added: 3, all in the witness.

**Not done, and disclosures.**
- No push, as the brief said.
- I did not copy the whole repository. The scratch repo is synthetic because the walk is the only thing that changed.
- I did not run the gate from the main checkout. That re-measurement belongs to the hand.
- Slip: my first witness invocation ran from the default cwd, the session worktree `libration-phase-1-784211`. It failed to load (`AttributeError`) and wrote nothing (`PYTHONDONTWRITEBYTECODE=1`). Every run after that used `python3 -P` with `PYTHONPATH` set to my worktree, with no `cd`.

**Drafted `CHECKER_CHANGES.md` entry** (the hand assigns the number; 32 is next after 31):

> ## 32 · 2026-10-11 — the stale-claim guard's tree walk reads what a clone holds, never a nested worktree (rulings 64 and 89)
> - **What changed:** `packages/spine/tests/test_corpus.py` (+80 −1, `97fc8131`). `test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`'s walk moves from `root.rglob("*")` to `_tree_files(root)`, which is `git ls-files -z --cached --others --exclude-standard`, falling back to the old walk when git is missing or the root is not a repository. Its assertions and messages are byte-unchanged. New witness `test_the_TREE_WALK_reads_what_a_CLONE_holds_never_a_NESTED_WORKTREE`.
> - **Why:** from the main checkout the walk swept the desktop app's session worktrees nested at `.claude/worktrees/<name>/` (hidden only by `.git/info/exclude`) and found the retired claim in other sessions' older `fix_plan.md` and `test_corpus.py`. A clean clone has none, so CI was green and every local gate was red.
> - **The refusal that found it:** the hand's R-2 gate run 1, `scripts/land.sh` in the main checkout, oracle RED, 2026-10-11.
> - **Control:** the witness is red on `rglob` (`FAILED (failures=1)`) and green on the git walk. AST inventory: 286 → 289 assertions, 0 base assertions removed or changed.
> - **Disclosed ceiling:** without git, the old walk returns, and with it the local red over nested worktrees. It fails loud, never silent.
> - **Doors owed:** an ordinary door and a bypass door that built none of it, on `97fc8131`. The bypass question: can a stale sentence now pass unseen? Untracked-not-ignored files are still read; ignored files no longer are.
> - **Revert:** `git revert 97fc8131` (one commit; no data, no migration).

**Revert line:** `git revert 97fc81312c24b344aed1dfd5fc2d5ff43c76394d`
