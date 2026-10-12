*Saved verbatim by the orchestrating hand from worker 4940's SubagentHandback message (the harness refuses sub-agent report writes; the harness neutralised control tags in the relay); extracted by scratchpad/handback.py at 11:33 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

RULING 64(b) DOOR, worker 4940. Subject: `test_corpus.py` at base a2eed0dfb and at tip 97fc81312, read-only from the worktree corpus-sweep-4938. Tip HEAD is still `97fc81312c24…`. `git status --porcelain` there gave 0 lines after my runs. No container named 4940 exists (`docker ps -a`, 0 matches), and none was started.

## BLOCKING

**None.** No check got weaker in a way that lets a stale sentence reach main unseen. The walk now reads less, but the only files it drops are ones that cannot land without first becoming tracked. Once tracked, the walk reads them, here and in CI.

## Advisory

- **A1. The walk now depends on git's environment, and the old walk did not.** `_tree_files` (tip :2858-2877) runs `git ls-files` with the inherited environment from `cwd=root`. I drove two cases on scratch repos:
  - **A stray `GIT_DIR`.** With `GIT_DIR` pointing at another repository, the listing silently lost `forced.md` and `tracked_then_ignored.md` (tracked in the real repository, matched by its `.gitignore`). No fallback fired.
  - **A copy inside another repository.** A tree copied without `.git` into a parent repository picked up the parent's `*.md` ignore and silently lost `docs/a.md`. No fallback fired.
  - The old walk reads both cases. Neither reaches main: the CI checkout (`actions/checkout@v4`, ai-code-gates.yml:48) sets no GIT_* variables and is its own repository root. This campaign has met this class before (evals/records/door-the-census-tooth-cure-three-2026-08-30.md:28, F43; crucible/boot.sh:45 unsets these variables).
  - **Cure:** pass `env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")}` to the call. Then require `git rev-parse --show-toplevel`, run with the same env and cwd, to resolve to `root`; otherwise return `root.rglob("*")`.
- **A2. The fallback is silent; "fails loud, never silent" overstates it.** I drove both branches.
  - **No git** (`PATH=/nonexistent`): the helper returned `map` (the `rglob` iterator) and read `.claude/worktrees/planted/*` again.
  - **Not a repository** (`git rev-parse` exit 128 on the scratch directory): it returned `map` and read `.claude/worktrees/x/fix_plan.md` and `docs/a.md`.
  - Neither branch prints or logs anything. The only notice is the comment at :2872-2874, and the docstring at :2859-2865 does not mention the fallback at all. The red is loud only where nested worktrees exist; elsewhere the fallback looks exactly like the old walk. That walk is wider, so nothing hides.
  - **Cure:** reword the draft register entry to "the fallback is silent and only ever wider; at worst it restores the local red over nested worktrees".
- **A3. The witness isolates git config only for building its fixture.** The `env` at :3025-3036 goes to the fixture's own `git()` calls, but the call under test, `_tree_files(root)` at :3047, inherits `os.environ`.
  - It sets `GIT_CONFIG_NOSYSTEM`, which works the same as `GIT_CONFIG_SYSTEM`.
  - `GIT_CONFIG_GLOBAL=os.devnull` does not cover the default ignore file `~/.config/git/ignore`. On this machine that file holds only `**/.claude/settings.local.json`, which is harmless.
  - The identity is fictional (`witness@example.edu`).
  - The A1 cure closes this gap too.
- **A4. Copying the guard's source creates a coupling, and it is acceptable.** The planted text (`inspect.getsource`, :3022-3024) is never read by any assertion; the witness only asserts which paths were walked. If the guard were renamed, `getsource` would raise `AttributeError`, which is a loud red. If the guard were reworded, the docstring's "carries both retired claims" would quietly become untrue, but no verdict would change. Typing the two strings directly would trip the sentinel count, so the device is sound.
  - The witness checks the helper, not the guard's verdict. Whether the main-checkout gate actually goes green still needs the hand's gate re-run, which the maker says was not done.
  - The witness bites:
    - **green:** `Ran 1 test … OK`, exit 0
    - **old walk patched back in memory:** `AssertionError: '.claude/worktrees/planted/fix_plan.md' unexpectedly found`, exit 1
    - **tracked-only sabotage:** `'untracked.md' not found in {'tracked.md'}`
    - **empty walk:** `'tracked.md' not found in set()`

## Mandate answers (evidence)

**1. Enumeration.** I re-derived the AST inventory (scratch `ast_inv.py`):
- Tests: 53 before, 54 after.
- Assertion calls: 286 before, 289 after.
- Base assertions missing or changed: 0.
- Only one function's AST changed, the guard, and its unparsed diff is one line: `-for path in root.rglob('*')` / `+for path in _tree_files(root)` (base :2932, tip :2956).

Each check in the guard:

| Check | Where (tip) | Status |
|---|---|---|
| Root (`parents[3]`) | | unchanged |
| Skip set `{.git,node_modules,dist,__pycache__,.pytest_cache,.venv}` | :2941 (base :2917) | unchanged |
| Retired-claim tuple | :2943 | unchanged |
| `declaring` scope | :2954 | unchanged |
| `is_file()` filter and root `fix_plan.md` exclusion | :2958 | unchanged |
| Text test (UTF-8 decode, else skip uncounted) | :2964 | unchanged |
| Suffix or size filter | | none, before or after |
| Sentinel count pinned at 2 | :2983 | unchanged |
| Offenders `== []` | :2989 | unchanged |
| Floor `read >= 300` | :2997 | unchanged |
| Enumeration source | :2956 | narrowed (by design) |
| Witness | :3001 | new |

**2. Reach on the tip worktree.**
- What each walk reads is identical: 1,752 files outside the walls plus 43 inside them, which I counted but did not open, for 1,795 each. That matches the maker's figure. Files read by one walk and not the other: 0 in each direction.
- `rglob` yields 2,149 entries and git yields 1,798. The 351 extra are 350 directories plus the worktree's `.git` file (already in the skip set). Git yields nothing that `rglob` lacks.
- No symlinks exist in that tree.
- In the main checkout the new listing has 1,798 entries, 0 of them under `.claude/worktrees`.
- Ignored entries there, by name only (classes the old walk read and the new one drops):
  - `.claude/worktrees/`
  - `.claude/.oriented/`
  - `.gstack/*` logs
  - `web/tsconfig.tsbuildinfo`
  - `web/node_modules/`, `web/dist/` and the `__pycache__/` directories (the old walk skipped these too)
  - one entry in a walled class, name withheld
- Drop classes: ignored files, untracked embedded repositories, submodule contents (no `.gitmodules` exists), nested worktrees. None of these lands as content unless force-added, and a force-added file is tracked and read: `forced.md` and `tracked_then_ignored.md` stayed offenders in the probe. **No bypass gained.**

**4. Edge cases** (probe on a scratch repository):
- **Symlink to a file:** listed by git; both walks read through it (`link_to_file.md` is an offender in both).
- **Symlink to a directory:** neither walk descends into it. Checked with Python 3.14.3 and 3.12.14.
- **Newline in a file name:** read by both walks.
- **Unmerged entries:** 3 raw `seed.md` entries become 1 after `set`.
- **Nested worktree that is not excluded:** git lists the single entry `.claude/worktrees/planted`, and `is_file()` skips it.
- **Subdirectory as root:** git lists paths relative to the working directory. With `root=.claude` it gives `worktrees/planted` only.

## Could not verify

- CI itself (ubuntu, Python 3.12, the runner's git version). I ran Python 3.14.3 with git 2.50.1, plus a separate `rglob` check on 3.12.14.
- The `safe.directory` "dubious ownership" error leading to the fallback: reasoned, not driven (it needs a second user id).
- I did not run the guard test over the tip tree, because it would open 43 files under walled paths. I replicated its loop instead, with walled paths counted but not opened.
- That the cure turns the main-checkout gate green, end to end. Not established; the evidence is only the names-only listing above.
- Sparse checkout and skip-worktree entries: not driven.
- Whether any harness runs the oracle with GIT_* variables set. My search of the instrument directories (scripts, evals, tools, .github, crucible/boot.sh, the spine tests) found only boot.sh unsetting them, and that search is not exhaustive.
- A note on my own runs: the 4-mode witness loop and the retired-claim grep were piped, so their exit codes were not captured. The green and red runs were repeated without a pipe (exit 0 and exit 1), and the grep output itself shows only the two sentinel lines at :2943-2944.

SAFE
