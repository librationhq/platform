*Saved verbatim by the orchestrating hand from worker 4939's SubagentHandback message (the harness refuses sub-agent report writes; the harness neutralised control tags in the relay); extracted by scratchpad/handback.py at 11:36 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4939: ordinary door over maker 4938's tree-walk cure. `claude/corpus-sweep-4938` @ `97fc81312` over main `a2eed0dfb`. Read-only. Ran 11:29–11:32 IST, 2026-10-11, by `date`. Python 3.14.3.

## Evidence by mandate item

**1. Design against the docstring.** All line numbers below are in `packages/spine/tests/test_corpus.py` at `97fc81312`.
- The docstring says "So the check is over the TREE, not over the file that was fixed" (:2923). The contrast it draws is between the tree and the one file that was fixed. The four voices it names were all tracked source files (:2919–2922).
- `_tree_files` (:2858–2877) lists the files from `git ls-files -z --cached --others --exclude-standard`: tracked files, plus untracked files git does not ignore. That is the repository's content plus anything `git add -A` would add, so the docstring justifies it.
- What the old walk read and the new walk does not:
  - Gitignored files that `skip_dirs` (:2941–2942) does not already skip: `.loop_done`, `*.pyc`, `.claude/.oriented/`, `.env`, `*.env` (`.gitignore:2,6,9,10,11`); `tsconfig.tsbuildinfo` (`web/.gitignore:3`); terraform droppings such as `crash.log` (`infra/.gitignore:11`).
  - Whatever the user's global excludes hide. On this machine that is `**/.claude/settings.local.json`.
  - Paths in `.git/info/exclude`. In the real checkout that file carries `.claude/worktrees/` (line 8) and `**/.claude/worktrees/` (line 13).
  - Nested worktrees that are not excluded. Git now lists each as one directory entry, and `is_file()` skips it (:2958).
- The tracked `.claude/hooks/libration-initiate.sh` and `.claude/settings.json` are still read.
- No clone holds any of the dropped files, and none of them is what the docstring meant. One narrowing is concrete: I planted the claim in `infra/crash.log` and the tip passed it unseen. A gitignored file cannot land, so this is a local-only narrowing. It is the one the maker's drafted entry already names ("ignored files no longer are").
- The fallback is `root.rglob("*")` on `OSError`/`CalledProcessError` (:2871–2875). It says nothing when it runs, but it is strictly wider. It can red over a nested worktree again; it cannot hide a tracked file. It is not a hole.

**2. The witness** (:3001–3054).
- On the tip, the class `TheLiveSeamRefusesHonestly`: `Ran 5 tests in 0.533s` · `OK` · exit=0.
- Sabotage 1, a scratch copy with `return root.rglob("*")  # SABOTAGE 4939` as the helper's first statement (`diff` against the tip showed only that line): `AssertionError: '.claude/worktrees/planted/fix_plan.md' unexpectedly found in {'.git/HEAD', …}` · `Ran 1 test in 0.099s` · `FAILED (failures=1)`, exit 1.
- Sabotage 2, tracked-only listing (`--others` removed): `AssertionError: 'untracked.md' not found in {'tracked.md'}` · `FAILED (failures=1)`, exit 1. So the witness refuses both going blind and narrowing to committed files.
- The nesting is a real worktree: `git("worktree", "add", "-q", ".claude/worktrees/planted")` (:3042). It is not a plain directory.
- The witness repo has no exclude line, so it exercises the directory-entry path. In my scratch repo, `git ls-files --others` with no excludes printed exactly `.claude/worktrees/planted/`.
- No third literal is added. The planted text is `inspect.getsource(...)` of the guard (:3022–3024). The sentinel count (:2967–2979, asserted ==2 at :2982–2987) counts lines in `test_corpus.py` that carry both `A40-RETIRED-CLAIM` and a forbidden string. `grep` finds the forbidden literals on exactly 2 lines, :2943 and :2944. The guard is green on the tip.

**3. Main-checkout measurement** (scratch replica).
- Setup: `git archive a2eed0dfb`, the three walled directories removed unopened, `git init -b main && git add -A && commit` (1755 files).
- Then `worktree add -b throwaway .claude/worktrees/planted`, the retired sentence appended to the planted worktree's `fix_plan.md`, and `.claude/worktrees/` added to `.git/info/exclude`. `status --porcelain` was empty.
- Base module: exit 1. `the RETIRED claim is still standing somewhere: ['.claude/worktrees/planted/fix_plan.md', '.claude/worktrees/planted/packages/spine/tests/test_corpus.py']` · `FAILED (failures=1)`. That is the same shape as the capture (`land-capture-r2.txt:587`).
- Tip module copied over the base: `Ran 1 test in 0.402s` · `OK` · exit=0.
- The cure still bites. With the claim planted in tracked `README.md` and in untracked `zz-door-4939.md` (plus the ignored `infra/crash.log`), the run went red naming `['README.md', 'zz-door-4939.md']`.
- Real main checkout, a read-only `git ls-files -z --cached --others --exclude-standard`: 1798 entries, **0** under `.claude/worktrees/`. Under `.claude/` only the two tracked files appear.
- Whole module on the tip (`PYTHONPATH`=worktree, worker 4939): `Ran 54 tests in 26.748s` · `OK` · exit=0. That is close to the maker's 25.352 s. The ~540 s figure is all of shard 5/6, `Ran 484 tests in 542.937s` (`land-capture-r2.txt:590`), not this module's share.

**4. AST inventory**, re-derived with my own script over `assert*`/`fail*` calls in test methods (`ast.unparse` multiset):
- tests 53 → 54, none removed, one added: the witness;
- assertion calls 286 → 289;
- base assertions missing or changed at the tip: 0;
- added: 3, all in the witness.

`git diff -U0`: the only `-` line is `        for path in root.rglob("*"):`. numstat `80	1`.

**5. Integrity checks.**
- `test_suite_integrity` on the tip: `Ran 6 tests in 34.353s` · `OK` · exit=0.
- `ARCHITECTURE_MAP.md:1037` lists `` `test_corpus.py` `` with no line numbers (0 matches for `test_corpus\.py:[0-9]`). `tools/archmap.py --check` still printed: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit=0.

## BLOCKING

**None.**

## Advisory

- **A1. The drafted entry's "It fails loud, never silent" overstates the fallback.**
  - The fallback (:2871–2875) does not announce itself. What is true is that it is only ever wider.
  - Cure: in the hand's `CHECKER_CHANGES.md` entry, write "the fallback is silent but only ever wider: it can red over a nested worktree again, never hide a tracked file." No code change is owed.
- **A2. `_tree_files` inherits the caller's git environment** (:2867–2870).
  - A user's global excludes file, and any `GIT_DIR`/`GIT_INDEX_FILE` in the environment, shape what it lists. The `read >= 300` floor (:2996–2999) catches only the blind case.
  - No gate script sets those variables: `git grep -E 'GIT_DIR|GIT_WORK_TREE|GIT_INDEX_FILE'` over `scripts/land.sh`, `evals/statespec_shards.py`, `evals/run_evals.py` and `.github/workflows/ai-code-gates.yml` exited 1.
  - Optional cure: pass `env={k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}` to that `subprocess.run`. Not owed.
- **A3. The witness tests the helper, not the guard.**
  - The guard's root is fixed at `parents[3]` (:2940). The witness's repo has no exclude line, so the excluded path that the real checkout takes is witnessed only by my uncommitted scratch replica above.
  - No cure is owed: git's exclude handling is standard and the directory-entry path is the harder case. Record that the end-to-end pairing came from this door's measurement.
- **A4. Do not carry "~540 s" as test_corpus's cost.**
  - It is shard 5/6's whole run (`land-capture-r2.txt:590`). The module alone is 26.748 s (this door) and 25.352 s (the maker).

## Could not verify

- CI, ubuntu-latest with Python 3.12 (`ai-code-gates.yml:42,48`), was not run. I did not observe whether `git ls-files` succeeds in the CI checkout. If it fails, the fallback reproduces the base behaviour exactly.
- `scripts/land.sh` in the real main checkout was not run (never-line). My main-checkout evidence is the scratch replica plus one read-only `git ls-files` of the real checkout.
- The no-git fallback path was not exercised.
- That the witness was written before the code rests only on the maker's report of red-first.
- Docker: container `spine-intake-test-pg-4939` count is 0 at the end. Volumes were not checked.
- The subject worktree was unchanged: `status --porcelain` 0 lines before and after, HEAD `97fc81312`.
- My scratch replica, archive and listing are deleted. The text captures remain under `…/scratchpad/4939/`.

SAFE
