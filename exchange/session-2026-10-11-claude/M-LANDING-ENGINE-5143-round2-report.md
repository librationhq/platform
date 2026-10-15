*Saved verbatim by the orchestrating hand from maker 5143's round-2 SubagentHandback message (the landing engine's addendum: ruling 290's split threshold as a manifest value, 400,000 bytes by default, measured by the CI door's own rule; branch claude/landing-engine-5143 at 3e564e0f3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:43 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried by any landing yet.*

MAKER 5143 — ADDENDUM: the coordinator's design input on ruling 290's threshold is built. It supersedes the figures of my first hand-back where they differ.

## STATE
- Clock (IST, `date`): the addendum's work ran 17:38:43 to 17:42; my run's close is now 17:42 (it was 17:36:53).
- Branch `claude/landing-engine-5143`, pushed at `3e564e0f347b8e59220407156645f5d6c105840b`. `origin/claude/landing-engine-5143` reads the same sha.
- `git log --oneline origin/main..HEAD` now has 6 commits. The newest is new:
  `3e564e0f3 tools/landing: ruling 290's split threshold is a manifest value, 400,000 bytes by default; the code PR refuses over it`
  The other five are unchanged (`eac9fb501`, `81f68fc56`, `0230ee1c6`, `f84627b40`, `45f55c552`).
- Base is still origin/main `35ce008d8` (STAGING-1 landed; I rebased once, at 17:00).
- Load before each run: 3.96 (17:40, tests); 4.00 (17:41, sample dry runs); 5.83 (17:42, two sabotages).

## WHAT CHANGED
- **The threshold is a manifest value.** `[records].split_bytes` sets the line the records lane is split under.
  - Default: `carry.SPLIT_DEFAULT = 400_000`, well under the door's cap.
  - The comment cites the reason: the door could not judge PR #335 at 761,123 bytes, under its 800,000-byte MAX_DIFF_BYTES.
  - The engine refuses a value that is not a whole number, or that is over the door's cap (read from `tools/door.py`'s MAX_DIFF_BYTES).
- **The size is measured by the door's own rule** (`carry.diff_bytes`):
  - `tools/door.py`'s MANIFEST_PREFIXES excluded (that is, `evidence/captures/`);
  - git's default rename detection, passed explicitly as `-M`;
  - bytes counted whole, over the tree against HEAD, which is exactly the PR's `base...head`.
  - The printed figure is that measurement, e.g. "its diff, measured as the CI door measures it, is 162,622 bytes, against the 400,000-byte split threshold (ruling 290; the door's cap is 800,000), under it".
- **`carry.size_line`** replaces `cap_line`:
  - A records part over the threshold with more than one file refuses: "…the split failed".
  - One file over it alone is ruling 290's remainder (ruling 28), recorded.
  - **The code PR over the threshold refuses.** It states the measured size, names each carried report and its bytes to move to the records lane, and says what the unit's own change weighs without them. If that alone is over the threshold, it adds "the unit itself must be split".
- The generated texts now say "each split under the 400,000-byte threshold (ruling 290; the CI door's cap is 800,000)".
- `CATALOGUE_MAP.md`'s ruling-290 row is updated; its counts are unchanged.

## EVIDENCE
- **Tests:** `python3 -m unittest packages/spine/tests/test_landing_engine.py`, 17:40 — "Ran 58 tests in 55.984s" / "OK". The count went from 57 to 58: one new control and one renamed, extended control.
  - Renamed and extended: `test_an_oversized_records_lane_splits_under_the_threshold_and_a_failed_split_refuses`. It checks the 400,000 default, the split under a manifest threshold of 11,000, the refusal of a threshold of 900,000, the failed split, and the one-file remainder.
  - New: `test_a_code_PR_over_the_threshold_refuses_naming_what_to_move`. Its refusal line opens "REFUSE: the code PR's diff is … bytes, over the 5,000-byte split threshold (measured as the CI door measures it; its cap is 800,000): move to the records lane …", and names `M-FX1-5002-round2-report.md (…)` and `DOOR-FX1-banner-5003.md (…)`.
- **Sabotage:** 2 of 2 controls turned RED through their own assertion — the threshold split disabled, and the code-PR refusal disabled. The other 28 sabotages of my first hand-back were run on the pre-threshold code.
- **Sample dry runs** on the same stand-ins, both exit 0, landing clones' porcelain 0:
  - **STAGING-1:** code PR 162,622 bytes, under 400,000. The records lane now splits into 2 parts:
    - part 1: 22 files (15 door, 7 maker or investigator), estimated 392,008 bytes;
    - part 2: 4 files (0 door, 4 maker or investigator), estimated 83,898 bytes.
    - PACKAGE `7c11031f0bd8b4ba`.
  - **J6:** code PR 267,634 bytes, under 400,000. Records lane in 2 parts:
    - part 1: 25 files (25 door, 0 maker or investigator), estimated 391,492 bytes;
    - part 2: 29 files (10 door, 19 maker or investigator), estimated 364,674 bytes.
    - PACKAGE `c77b8a63ec254065`.
  - Texts are in `<S>/5143/stg/final2/` and `<S>/5143/j6/final2/`. Each now includes a README per part (`README-records-1-*`, `README-records-2-*`).
  - Fact diff unchanged: STAGING-1 8 of 337 absent, J6 26 of 554 absent, for the reasons in my first hand-back.

## FILES CHANGED SINCE THE FIRST HAND-BACK (lines; sha256, 16 hex)

| file | lines | sha256 (16 hex) |
|---|---|---|
| `tools/landing/carry.py` | 288 | `461e1c97028e0f25` |
| `tools/landing/__main__.py` | 219 | `58a51a76787fdbda` |
| `tools/landing/texts.py` | 381 | `2b3c1d6f46e36f3f` |
| `tools/landing/CATALOGUE_MAP.md` | 239 | `15ab99185a8b49cd` |
| `packages/spine/tests/test_landing_engine.py` | 878 | `d8e998e942db4468` |

Every other file is as reported before.

## WHAT I DID NOT DO
- No `run`, `gate` or `records` on a real unit (unchanged from my first hand-back).
- The shard runner's single-module form was not re-run after this change. Its last run, at 17:34, was GREEN at 57 tests.
- Python 3.12 was not re-run after this change. Its last run, at 17:35, was OK at 57 tests.
- The code PR's "what to move" list names the code lane's two reports. Under ruling 279's letter those two are the code lane, so for a code PR over the threshold the real remedy is usually splitting the unit itself. The line says so when the remainder alone is over.

## REVERT
`git revert --no-edit 3e564e0f3 eac9fb501 81f68fc56 0230ee1c6 f84627b40 45f55c552` on the branch. Nothing is on main.

Branch sha pushed: 3e564e0f347b8e59220407156645f5d6c105840b
