*Saved verbatim by the orchestrating hand from worker 4940's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes; the harness neutralised control tags in the relay); extracted by scratchpad/handback.py at 11:49 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

ROUND 2, DOOR 4940 (ruling 64(b)): `97fc81312` → `d5aad2b51`, read-only. The cure weakens nothing, and both of round 1's narrowing cases are closed. My verdict is SAFE. The only open points are two wording errors in the drafted register entry.

**Tree state.** In the worktree, `git status --porcelain` gave 0 lines before my runs and 0 after (0 with `--ignored` too), and HEAD is still `d5aad2b51cf8…`.

## BLOCKING

**None.** Wherever the cured helper uses git's listing, the only files it leaves out are ignored untracked files, embedded repositories and nested worktrees. None of these can land without becoming tracked, and tracked files are always listed.

## Advisory

- **A1. The register entry misstates my round-1 report.** It says I signed "SAFE on 97fc8131 with A1–A3". That report carried A1–A4; A4 was judged acceptable and needed no cure.
  - **Cure:** "with A1–A4; A1–A3 cured in d5aad2b5; A4 needed no cure."
- **A2. "At worst it restores the local red over nested worktrees" understates the fallback.** The fallback is the old walk, so it restores every old local red. In the main checkout that also covers ignored files (`.gstack/*` logs, `web/tsconfig.tsbuildinfo`, `.claude/.oriented/`) and embedded repositories. The same wording appears in the register entry and the docstring (:2873-2874).
  - **Cure:** "…at worst it restores the old walk's local reds (nested worktrees and ignored files)."

## Evidence

**(1) Every check, before and after.**
- AST inventory, re-derived:
  - `97fc→d5aa`: tests 54 → 55; assertions 289 → 290; base assertions missing or changed: 0.
  - `a2ee→d5aa`: tests 53 → 55; assertions 286 → 290; 0 missing or changed.
- The guard's source, byte-diffed from base to tip, differs in one line only: `-for path in root.rglob("*")` / `+for path in _tree_files(root)`.
- New code: `_tree_files` strips every `GIT_*` variable (:2876); it compares `rev-parse --show-toplevel` with `root`, both resolved (:2883-2885); its fallbacks are at :2885 and :2892. `_fixture_git` (:2897) is called only by the two witnesses.
- `GIT_CEILING_DIRECTORIES` stripped: git now finds the parent repository, the top-level check fails, and the walk falls back (`map`), so nothing is narrowed.
- `core.worktree` in the repository's own config: **97fc was narrower here, which I missed in round 1** (`list`, old-minus-walked `['c.md']`). The tip falls back (`map`, `[]`).
- Linked worktree (a `.git` file): the tip returns a `list` and old-minus-walked is `[]`.
- A caller-set `GIT_CONFIG_GLOBAL` with an excludes file naming `plain_untracked.md` and `forced.md`:
  - 97fc dropped `plain_untracked.md`; the tip reads it, so the tip is wider.
  - `forced.md` (tracked) was listed by both, because ignore rules never filter `--cached`.
  - The user's real global excludes still apply. On this machine that is `~/.config/git/ignore`, which ignores only `**/.claude/settings.local.json`. They can hide only untracked files, which CI never holds.
- Tip worktree: the helper returns a `list` of 1798 entries; the old walk finds 1798 files outside `.git`; old-minus-walked is 0.

**(2) My own round-1 scratch cases, re-driven with my own script.**
- Stray `GIT_DIR`:
  - 97fc walked `['.gitignore','link_to_file.md','new\nline.md','plain_untracked.md','seed.md']`.
  - The tip walked those plus `'forced.md'` and `'tracked_then_ignored.md'`.
  - What the tip still leaves out: `planted/*`, `ign/hidden.md`, `nested_repo/n.md`, all by design.
- Copy inside a parent repository:
  - 97fc walked `['docs/b.txt']`.
  - The tip returned `map` and walked `['.claude/worktrees/x/fix_plan.md','docs/a.md','docs/b.txt']`, old-minus-walked `[]`.
- Each half of the cure has its own biting witness case (I sabotaged the helper in memory):

  | Sabotage | Result | Failing case |
  |---|---|---|
  | none (green) | 2 run, 0 failures, exit 0 | none |
  | 97fc's helper | 2 failures, exit 1 | `+ ['ignored-but-tracked.md']` and `+ ['docs/a.md']` |
  | strip removed | 1 failure | stray `GIT_DIR` |
  | top-level check removed | 1 failure | copy inside parent |

**(3) A3 and A4.**
- **A3 is answered.** The call under test now strips `GIT_*` itself (:2876), and the fixture's own git calls go through `_fixture_git`.
- **A4 needed no cure and is unchanged.** It was accepted in round 1.

**(4) The register entry against the bytes.**
- True at `d5aad2b51`:
  - +158 −1
  - the `GIT_*` strip
  - the top-level check
  - the guard's assertions byte-unchanged
  - two witnesses
  - F43 at :28 and `boot.sh:45`
  - red before each cure, green after
  - 286 → 290 assertions
  - the revert order: I drove `git revert --no-edit B A`, newest first, in scratch and it gave exit 0.
- Wrong: the doors line (A1 above) and the "at worst" ceiling (A2 above).

**(5) Whole module and suite integrity, worker 4940.** One shell call each.
- `test_corpus`: `Ran 55 tests in 24.913s` · `OK`, exit 0.
- `test_suite_integrity`: `Ran 6 tests in 34.654s` · `OK`, exit 0.
- `docker ps -a | grep 4940` printed nothing, so the container count is 0.

## Could not verify

- CI itself (ubuntu, Python 3.12).
- The "dubious ownership" path.
- A `.git` file pointing at another repository's admin directory.
- A case-only path mismatch at `rev-parse`. That case would fall back, which only makes the walk wider.
- The register's "R-2 gate run 1" claim. It is the hand's record, and I did not open it.

Disclosure: the module run's guard read the tip's whole tree, including 43 files under walled paths. None of their contents were printed.

SAFE
