*Saved verbatim by the orchestrating hand from worker 4940's SubagentHandback message (round 3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4940, round 3: CHECKER_CHANGES entry 32 at `809a418ec`, read-only. I refuse the entry as written: one clause is false, and the fix is one line. Everything else in it checks out. `git status --porcelain` showed 0 lines before and after; no 4940 container exists.

## Verdict on the entry

- **A1 (doors line) is carried exactly.** It reads: "SAFE on `97fc8131` with A1–A4; A1–A3 cured in `d5aad2b5`; A4 needed no cure". Door 4939's two SAFE verdicts are confirmed by its reports' subject lines (`97fc81312`, `d5aad2b51`) and their last line, `SAFE`.
- **A2 (ceiling sentence) is carried exactly**, in the entry and in the `699abca71` docstring (:2874-2875).
- **Counts are right on both of the maker's definitions** (my `count3.py`):

  | Revision | (a) asserts in test methods | (b) asserts file-wide |
  |---|---|---|
  | a2ee | 286 | 287 |
  | 97fc | 289 | 290 |
  | d5aa | 290 | 291 |
  | 699a | 290 | 291 |
  | 809a | 290 | 291 |

  - (a) includes 24 `with self.assertRaises` calls at every revision; there are 0 `fail*` calls.
  - (b) adds one call, in `_pass_event`, at :2003.
  - Tests go 53 → 55. Base assertions changed: 0.
- **Other claims checked against the bytes:**
  - "+159 −1": `git diff --numstat a2eed0dfb 699abca71` gives `159 1`.
  - The only line removed is `-        for path in root.rglob("*"):`.
  - The register's last numbered entry is 31 (:678), so 32 is next.
  - Ruling 235 is at `RULINGS_2026-10-11.md:5`.
  - The revert order works: newest-first was driven in scratch round 2 and exited 0.
- **The false clause:** "docstring only, verified AST-equal by the hand". The delta is docstring only (+2 −1). But a docstring is part of the AST: `ast.dump(d5aa) == ast.dump(699a)` gives **False** on the raw trees, and **True** only once docstrings are removed. "AST-equal" overstates what is true. Corrected clause:

  > the round-3 delta `699abca7` is docstring only (+2 −1, `_tree_files`'s docstring); its AST equals `d5aad2b5`'s once docstrings are set aside.

  (I can't confirm what the hand actually ran, so the corrected clause names the measured fact, not the hand.)

Could not verify:
- "The hand's R-2 gate run 1 … RED"; I did not open the hand's record.
- That the nested `fix_plan.md`/`test_corpus.py` files carried the claim; I did not run the guard over the main checkout.

REFUSED
