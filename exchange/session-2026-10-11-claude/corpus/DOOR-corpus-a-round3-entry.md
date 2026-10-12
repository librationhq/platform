*Saved verbatim by the orchestrating hand from worker 4939's SubagentHandback message (round 3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4939, round 3: entry 32 at `809a418ec`. Every line checks out against the bytes; one advisory wording fix below. Worktree status was 0 lines before and after; my container count is 0.

## Verdict on the entry

- **What changed:** right. `git diff --numstat a2eed0dfb 809a418ec` gives `159 1` on `test_corpus.py`. Against main, the only removed line is `for path in root.rglob("*"):`. Both witness names exist, at :3032 and :3077.
- **Delta `699abca7`:** docstring only. With docstrings stripped, `d5aad2b51` and `699abca71` compare AST-equal: `True`.
- **Ceiling sentence:** matches the docstring at :2873–2875.
- **F43 citation:** `door-the-census-tooth-cure-three-2026-08-30.md:28` is F43, and `crucible/boot.sh:45` is the `unset GIT_DIR …` line.
- **Controls:** my sabotage runs reproduced both reds named. That a red came before each cure is the maker's account.
- **Counts, both definitions right.** My own `ast` script, revisions `a2eed0dfb`/`97fc8131`/`d5aad2b5`/`699abca7`/`809a418e`:
  - (a) `assert*` calls inside `test*` methods: 286/289/290/290/290. Of these, 24 are `with self.assertRaises` contexts. There are 0 `fail*` calls.
  - (b) file-wide: 287/290/291/291/291. The one call outside a test is the `assertEqual` in `_pass_event` (at :2000 on main, :2003 from `d5aad2b5` on).
- **Doors line:** correct about door 4939 (SAFE on `97fc8131` and on `d5aad2b5`).
- **Revert:** newest first, which is the right order.
- **Number 32:** follows entry 31 (the register's last heading before 32 is at line 678). The ruling-235 basis is real (`RULINGS_2026-10-11.md:5`).

## BLOCKING

**None.**

## Advisory

- **A1. "+159 −1 over `97fc8131`, `d5aad2b5` and `699abca7`" reads as if those three commits were the base.**
  - Corrected line: `(+159 −1 over \`a2eed0dfb\`, across \`97fc8131\`, \`d5aad2b5\` and \`699abca7\`)`.

## Could not verify

- Door 4940's verdicts, its A1–A4, and the hand's AST check. My own AST comparison agrees with the hand's.
- CI, and `land.sh`.

SAFE
