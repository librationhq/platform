*Saved verbatim by the orchestrating hand from worker 5061's round-5 SubagentHandback message (DOOR-TERM1-b round 5, the ruling-64(b) door's final re-read over TERM-1's round 5, 8eda4e00a..a9e3f5363; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:23 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5061, round 5: the ruling-64(b) door's final re-read of TERM-1's round-5 changes (`8eda4e00a..a9e3f5363` on `claude/term1-correction-hold-5056`). I only checked. Nothing was written in W or in any repository, and there was no fetch, push or gate.

**Verdict: SAFE.** Round 5 only adds assertions and changes docstrings, one code comment and the register. Both of my round-4 advisories are taken, and the newly pinned tail goes red when I sabotage it.

**State, measured (`date`, IST).**
- Opened 07:16:47 on 2026-10-12. W HEAD was `a9e3f53636f3c0815b9ae0a668d24699b189927f`, as expected. Porcelain 0 lines, containers matching 5061: 0, no leftover of mine.
- `git log 8eda4e00a..HEAD` lists the seven commits.
- Closed 07:22:34. HEAD unchanged, porcelain 0, containers 0, both exports deleted. `ratify.py` in my export compared equal to pristine (`cmp`) before deletion.

**Method.**
- Fresh `git archive` exports of `a9e3f5363` and `8eda4e00a`, with the walled pathspecs excluded. I confirmed `sheets/`, `founder-lane/` and `sealed-lane/` were absent.
- `git diff --shortstat 8eda4e00a..a9e3f5363` gives `6 files changed, 105 insertions(+), 6 deletions(-)`.
- Module runs: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5061 PYTHONPATH=<export> python3 -P -m unittest …`, one module per call.

## 1 — Assertion counts, round 4 → round 5 (Python by AST, vitest by `expect(` chain)

- **`test_terminal_correction_hold.py`: 51 → 53, nothing removed, two added:**
  - `self.assertIn("'Not ours' would close the card over the people it names.", str(refused.exception))`
  - `self.assertTrue(str(refused.exception).endswith('Nothing was written.'), str(refused.exception))`
- **`Holds.test.tsx`: 104 → 108, nothing removed, four added** (two in each silent-word case):
  - `expect(queryByText(NEUTRAL_LINE)).toBeNull()`
  - `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)`
  - Its three removed lines are the two destructurings that gained `queryAllByText` (one of them re-wrapped). No assertion changed.
- **No skip or expected-failure marker** on either side: `it/test/describe.skip|only|todo`, `xit`, `xdescribe`, `skip`, `expectedFailure` all count 0.
- **Product files.** `ratify.py` and `worker.py` are AST-equal once docstrings are ignored (`True` for both). The `Holds.tsx` diff (+8 −1) sits entirely inside the JSDoc comment above `UNSTAGED`.

## 2 — My round-4 A1 taken (`378c019eb`)

- The commit appends a dated line (07:05 IST) to the round-4 note, +5 −0.
- It says the round-4 note's "Assertions added, none removed" "is wrong for one assertion".
- It quotes the CONTROL assertion before and after:
  - **Before:** `self.assertEqual((organ.TheTerminalHolds._base(conn, tenant, control), self._dispositioned(conn, tenant, control)), ("closed_not_campus", 1))`. This matches `a7664287d`'s test file at lines 393–396.
  - **After:** the `for leg, card in (("CONTROL", control), ("CONFESSED", confessed), ("NONHARM", nonharm))` loop, with the `_holds == []` precondition and the same tuple with `card` in place of `control`. This matches `8eda4e00a`'s lines 429–432.
- The quote matches the diff I recorded in round 4.

## 3 — My round-4 A3 taken (`264adf030`): the refusal's tail is pinned

- I re-drove one red in my export by dropping "Nothing was written." (`ratify.py:459` `"Nothing was written.")` → `"")`).
- V1 and V2 both went **RED**, each with `AssertionError: False is not true : DRAFT, not locked: a harm correction on this card is not yet made right (awaiting_confession). 'Not ours' would close the card over the people it names. ` (`Ran 7 tests in 44.532s` / `FAILED (failures=2)`).
- I then restored the file ("restored: cmp equal").

## 4 — The note (`a9e3f5363`)

- **Append-only.** The diff is one hunk, `@@ -772,3 +772,47 @@`, and round 4's file is a byte prefix of round 5's (`cmp`).
- **Both register commits only add lines:** `378c019eb` is `5 0` and `a9e3f5363` is `39 0`.
- **"None changed in round 5" is true** by my count. The four vitest assertions and the two Python assertions it quotes as added are exactly my additions.
- **Revert order.** The note gives `bbfab05dd 633dd7130 fef690935 264adf030 a81d101fe`. That is `git log --format=%h 8eda4e00a..a9e3f5363` (`a9e3f5363 bbfab05dd 633dd7130 fef690935 264adf030 378c019eb a81d101fe`) without the two register commits, which the note says stay because the register is append-only.

## 5 — Modules on the pristine round-5 tip, each run once

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 7 tests in 50.741s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 75.303s` / `OK`, `[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)` |
| test_suite_integrity | `Ran 6 tests in 38.932s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 20.859s` / `OK` |

- `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- The person-data guard (`packages.spine.pii.non_fictional_pii`) over `git diff --unified=0 8eda4e00a a9e3f5363` printed `added lines scanned: 105 | lines with kinds: 0 | kinds: {} | whole-text kinds: []`.

## 6 — Close
W unchanged (HEAD `a9e3f5363…`, porcelain 0), containers 0, exports deleted.

## BLOCKING

**None.**

## Advisory

- **A1. Still open from earlier rounds; none of these is a bypass.**
  - The read-before-lock race, graded P2, in the organ and in `dispose_not_campus`.
  - AC15-1's two over-strict invariants, on the hand's docket.
  - Ceiling 4's field-requirement question and item 42, which are the founder's.
  - `LateDisposition.tsx:96`.
- **A2. Round 5's new words are docstring statements I did not drive.** These are the "confession can run first" qualification, the triage-side consequence, and ceiling 4's two precisions. The maker states them as door readings, not drives.

## Could not verify

- I did not run the web tests or `tsc`. Section 1's vitest result is a text count of `expect(` chains, and `Holds.tsx`'s comment-only change is from reading the diff.
- The round-5 docstring claims (A2) are the maker's and the other doors' readings; I did not drive them.
- Token cost was not measured.

SAFE
