*Saved verbatim by the orchestrating hand from worker 4939's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:46 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4939, round 2: re-check of `claude/corpus-sweep-4938` at `d5aad2b51`, which sits over `97fc81312`. Verdict: no blocking finding; SAFE. Python 3.14.3; finished 11:45 IST by `date`. The subject worktree's `git status --porcelain` showed 0 lines before and after, and HEAD stayed `d5aad2b51`. The numstat is `100 22` over round 1 and `158 1` over main. All line references are to `packages/spine/tests/test_corpus.py` at `d5aad2b51`.

**1. My A1 and A2 against the bytes.**
- **A1 (the wording) is answered.** The docstring at :2873 now reads "**The fallback is silent and only ever wider; at worst it restores the local red over nested worktrees.**" The comment at :2889 says the same.
- **A2 (the environment) is answered.** :2876 builds the git environment as `env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}`, and the toplevel comparison sits at :2883–2885.
- **Stripping every `GIT_*` changes nothing a gate relies on.** I ran `git grep -n -E 'GIT_[A-Z_]+'` over `scripts/land.sh`, `evals/statespec_shards.py`, `evals/run_evals.py`, `.github/workflows/ai-code-gates.yml` and `crucible/boot.sh`. The only hits are in `crucible/boot.sh`: :45–46 (`unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY …`), :47 (`export GIT_NO_REPLACE_OBJECTS=1`, which does not affect `ls-files`) and :218, a comment. The three variables you named:
  - **`GIT_CEILING_DIRECTORIES` stripped:** git can only discover a parent repository, and the toplevel check then falls back to the wider walk.
  - **`GIT_CONFIG_*` stripped:** if an environment-injected `safe.directory` were lost, git would refuse with an error, which also falls back to the wider walk.
  - **`GIT_TERMINAL_PROMPT`:** `rev-parse` and `ls-files` make no network calls, so it is irrelevant.

**2. The new witness bites, red first.** I ran it on a scratch `git archive` copy of the tip, with the walled directories removed unopened.
- **Round 1's helper swapped in** (the change confined to the helper's span):
  - `(case='a stray GIT_DIR')` failed: `AssertionError: Lists differ: [] != ['ignored-but-tracked.md']`.
  - `(case='a copy inside another repository')` failed: `AssertionError: Lists differ: [] != ['docs/a.md']`.
  - `Ran 2 tests in 0.293s` · `FAILED (failures=2)`, exit 1. The round-1 witness passed.
- **Only the stripping removed** (`env = dict(os.environ)`): the stray-`GIT_DIR` case failed with the same assertion, `FAILED (failures=1)`.
- **Only the comparison removed:** the copy-inside case failed with `[] != ['docs/a.md']`, `FAILED (failures=1)`.
- So each half of the cure is witnessed on its own.
- **Green on the tip**, class `TheLiveSeamRefusesHonestly`: `Ran 6 tests in 0.683s` · `OK`, exit 0.

**3. The toplevel comparison** (driven with the tip's `_tree_files`; on this host `/tmp` and `/var` are symlinks):
- **Tip worktree (its `.git` is a file):** git listing, 1798 entries, 0 under `.claude/worktrees/`.
- **Main checkout (its toplevel is itself):** git listing, 1798 entries, 0 under `.claude/worktrees/`.
- **Subdirectory root `packages/spine`:** fallback (`map`, the rglob). That is wider, and the guard always passes the repository root (`parents[3]`).
- **A nested worktree's root under main:** git listing of its own tree, 1941 entries, 0 under `.claude/worktrees/`.
- **The `/tmp/...` spelling of a `/private/tmp` repository:** git listing, 1 entry. Both sides resolve to the same path.
- `TMPDIR` is `/var/folders/...`, so the round-1 witness passing also exercises the `/var` → `/private/var` case.

**4. Whole module, integrity and inventory** (worker 4939).
- `test_corpus`: `Ran 55 tests in 25.483s` · `OK`, exit 0.
- `test_suite_integrity`: `Ran 6 tests in 34.050s` · `OK`, exit 0.
- **AST inventory, `97fc81312` → `d5aad2b51`:** tests 54 → 55, assertions 289 → 290, 0 missing or changed. The one added assertion is in the new witness.
- **From main (`a2eed0dfb`):** 286 → 290, 0 changed.
- Over main, the only removed line is still `for path in root.rglob("*"):`.
- The retired literals appear on 2 lines only.
- `tools/archmap.py --check`: "byte-equal to regeneration", exit 0.

**5. My A3.**
- **`_fixture_git` (:2897–2907) makes the round-1 witness stronger.** Before, the fixture inherited the caller's environment wholesale, so a stray `GIT_DIR` would have pointed the fixture's own `init`/`add`/`commit`/`worktree add` at another repository. Now it is hermetic, and its assertions are AST-unchanged.
- **The real checkout's excluded path still has no committed witness.** `info/exclude` appears only in prose (:2864, :3037). No witness writes an exclude line.

## BLOCKING

**None.**

## Advisory

- **A1. The excluded path is witnessed only by this door's measurements.**
  - Those are the round-1 scratch replica and the live main-checkout probe above (0 entries under `.claude/worktrees/`).
  - No cure is owed. If wanted, add a subTest to the round-1 witness that appends `.claude/worktrees/\n` to `root/.git/info/exclude` before calling `_tree_files`.

## Could not verify

- I did not run CI (ubuntu-latest, Python 3.12), so I have no evidence on how `rev-parse` behaves in the CI checkout. Any failure there falls back to the base walk.
- I did not run `scripts/land.sh` (it is on the never-line).
- I did not exercise the no-git-binary path.
- That the witness was written red-first rests on the maker's account. My own reds came from sabotage, after the code existed.
- Container `spine-intake-test-pg-4939` count is 0 at the end. I did not check Docker volumes.

SAFE
