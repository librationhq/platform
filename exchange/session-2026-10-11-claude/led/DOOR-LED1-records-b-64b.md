*Saved verbatim by the orchestrating hand from worker 4974's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:19 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

## 64(b)

**Enumeration.** Definition: the multiset of `ast.unparse` over every call whose callee name starts with `assert` or `fail`, inside each `def test*`. Other defs (helpers) are counted apart, and bare `assert` statements separately (there are none).
- `test_capability_ledger.py` at `a2eed0dfb`: 3 test defs, 12 calls (10 distinct, 1/8/3 per test); 23 helper defs with 0 such calls.
- At `73280ee01` the multiset is identical: 0 base statements missing, 0 changed, 0 added. The 1/8/3 split equals door 4846's B:108.
- `tools/ledger_disposition.py`: absent at base. At tip it has 0 test defs, 17 helper defs and 0 calls.
- `tools/stranger_sources.json`: data only.
- The entry's "checks before and after" line is **true but defined differently**. It cites 4847's 19-row gate-level table (I recounted C:27–45: 17 unchanged, 1 strengthened, 1 new) and 4846's counts. It does not use an assertion multiset, and nothing in it contradicts mine.

**The pin, recomputed from the bytes.**
- Base: 212 ids hash to `d32f7bb4…`. Tip: 320 ids hash to `0aebd07356ad…fe32`. Both equal their constants.
- The tip's first 212 lines equal the base file exactly. 0 ids dropped, 0 duplicates.
- The ledger goes from 212 to 320 rows and loses no row. Two rows change only their state cell, GREEN → AMBER. The 108 added rows are RED 100, SCOPE-PHASE-2 6, SCOPE-PHASE-3 1, SCOPE-PHASE-5 1.
- So a wider set is pinned and nothing is dropped.

**Weakening:** none found. `_refusals` only appends to the incumbent `check()+_id_refusals()`. A loader that returns `(None, [])` raises.

**Sabotage** (scratch copy of `73280ee01`, git-indexed, walled paths excluded, Python 3.14.3):
- Unsabotaged: rc=0, `OK`.
- S1: `_shape`'s enum accepts any REASONS value. Result: rc=0 `OK` on the real data. The sabotage survives because no test witnesses the enum.
- P1: L-S1's `reason_code` set to `UNKNOWN_DISPOSITION` in baseline and map, view re-rendered, manifest re-pinned, guard intact. Result: rc=1, `LED1 SCHEMA [L-S1]: Value is outside the closed enumeration.`
- P2: the P1 plant plus S1. Result: rc=0 `OK`.

**Entry lines checked against the bytes:**
- 25 paths, 78583 insertions, 17 deletions (20 added, 5 modified).
- Checker 71911 bytes, `dc209f8b…`. API 53455 bytes, `3e62511b…`, 839 lines.
- Register 288e0021 against main's 5ad0f492, both 2603 bytes.
- Ledger +157 −13. CHECKER_CHANGES.md +19, then +44, both with 0 deletions; its first 192237 bytes hash to `fcb39049…`.
- Manifest: 3 artifacts and 25 sources (5 with `ref` None).
- A/B/C report sizes and digests match. Every C:n citation I checked is correct, and the number 32 follows 31.

## BLOCKING
**None.**

## Advisory
- **A1. The entry says it carries "every advisory the three doors left standing", but it omits C:104.** C:104: CHECKER_CHANGES.md is not declared through `Landing-Append-Only`, so check 2 does not guard it.
  - This was already true before (f05c1bc6b and e1273607a declared nothing), so it is not a weakening.
  - Fix: carry C:104 in the entry, and have the landing declare the trailer, which is stricter.
  - The entry also leaves out the C:114–115 items 4847 could not verify.
- **A2. "Which the landing commit carries" states a future fact in the present tense.** Neither `73280ee01` nor `6dee3e203` has a `Landing-Basis` trailer.
- **A3. The REASONS enum is the only site that refuses an unknown disposition.** By reading lines 644–652 and 665: an unknown reason passes the coherence check and skips EARNED_PROMOTION's record demands. The ruling-99 witness owed under ceiling 1 should plant P1.
- **A4. The enumeration cannot be reproduced from the entry alone.** The entry gives commands for the numstat and the prefix hash. Its enumeration, though, rests on door reports that are "not in this tree" and on 4846's scratch scripts, and it gives no definition or command of its own. Fix: add the definition above, the result (3/12/10, identical) and the command.

## Could not verify
- No full oracle, `check_landing`, CI or Ubuntu 3.12 run. One module only, on macOS.
- Whether the baseline and map content is correct, the off-repo evidence, and the founder's Q93 selection.
- My slips, both harmless:
  - A `cd /dev/null` in one command chain; it failed and changed nothing.
  - A pipe to `tail` hid the first run's exit status. That run was red because the incumbent check needs `git ls-files`; `git init` plus `git add` in scratch fixed it.
- Scratch is deleted. Worker 4974 has 0 containers. The subject worktree has 0 porcelain lines, HEAD `6dee3e203`.

SAFE
