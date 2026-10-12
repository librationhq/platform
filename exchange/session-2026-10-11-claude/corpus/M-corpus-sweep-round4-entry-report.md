*Saved verbatim by the orchestrating hand from worker 4938's fourth SubagentHandback message (round 4; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:58 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The maker corrected the hand's two count definitions by measurement: 290 is every assert call inside test methods including assertRaises contexts; 291 adds one call in a helper.*

MAKER 4938, round 4 (records). Local only, not pushed; the tree is clean.

**Commit:** `809a418ec75396cb17dc61ed5db8138b63f2681b` on top of `699abca71`. numstat `12	0	exchange/CHECKER_CHANGES.md`; no code change.

**Runs:**
- `test_corpus` (worker 4938, PYTHONPATH): `Ran 55 tests in 30.614s` · `OK`. The container was gone afterwards (count 0).
- `test_suite_integrity`: `Ran 6 tests in 41.682s` · `OK`.

**The brief's two assertion-count definitions do not match what I measured.** `ast` gives:
- **290** = `assert*` calls inside `test*` methods. This already includes the 24 `with self.assertRaises(...)` calls.
- **291** = `assert*` calls file-wide. The extra call is the `assertEqual` in the helper `_pass_event` at :2003.

The entry carries my measured definitions, not the brief's.

**Heading:** `## 32 · 2026-10-11 — the stale-claim guard's tree walk reads what a clone holds, never a nested worktree (rulings 64 and 89)`. The line below it says the number is provisional and the landing order may renumber it.

**Doors line:** `- **Doors:** door 4940 (ruling 64(b), bypass) signed SAFE on `97fc8131` with A1–A4; A1–A3 cured in `d5aad2b5`; A4 needed no cure; door 4939 (ordinary) signed SAFE on `97fc8131` and on `d5aad2b5`; door 4940 signed SAFE on `d5aad2b5`; the round-3 delta `699abca7` is docstring only, verified AST-equal by the hand.`

**Revert:** `git revert 809a418ec75396cb17dc61ed5db8138b63f2681b`

809a418ec75396cb17dc61ed5db8138b63f2681b
