*Saved verbatim by the orchestrating hand from worker 4937's fourth SubagentHandback message, round 4 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:01 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `e6606a2b3` over `217e84054`, tree clean, numstat as stated, journey 1 unchanged at `fb3aea824dd8ecfc`, `AttemptUnsent` present, not pushed.*

# MAKER 4937, round 4: legacy test steadied, unsent words echoed, JSON status fixed

**Commit:** `e6606a2b39acfa5b9fd255a765679bbca3e4462b`, one commit over `217e84054`. Local only, not pushed. Tree clean (0 porcelain lines), container count for 4937 is 0, clock 13:00 IST.

**Numstat:**
- ARCHITECTURE_MAP.md 3/2 (regenerated)
- member_front_door.py 9/3
- web_attempts.py 7/0
- test_fd1c_native_gate.py 56/34 (the 34 removed lines are almost all the legacy test's re-indent)

## Cure 1: base test edit (ruling 64; the register entry is yours)
In `test_web_authority_stopped_legacy_reports_still_land`, the 3 base statements now sit inside 1 statement. The AST check confirms the body inside the `with` is identical to the base body.
- **Before:** `reports, _ = self._counts()` / `self.attempts.AUTHORITY.stop_and_wait()` / `try: … finally: self._serve(T1)`
- **After:** `with self._admitting():` wrapping exactly those three statements.

I also restored the two original test names and dropped the sort-order `ponytail:` comment.

**Order check:**
- Default order: `Ran 25 tests in 57.038s` / `OK`
- Two landing tests first (a scratch runner lists them, then the rest in default order): `Ran 25 tests in 55.183s` / `OK`

## Cures 2 and 3: red first
- **Red on `217e84054`:** `Ran 1 test in 17.668s` / `FAILED (failures=2)`
  - `(landed=False, kind='html')`: `AssertionError: Lists differ: [] != ['The ramp at the east entrance of Loop Ha[111 chars], '']`
  - `(landed=True, kind='json')`: `AssertionError: 200 != 201 : {"initial_outcome":{…"initial_disposition":"admitted"…`
- **Green:** `Ran 1 test in 17.729s` / `OK`

## What the code does now
- **Cure 2.** `receipt()` raises a new `AttemptUnsent(Unavailable)` when its read finds the attempt still ISSUED. That read holds the row lock (`FOR UPDATE`) and checks the person's own cookie. The `CommitUnconfirmed` handler then answers `unavailable(RESCUE_CLOSED + readonly_words(values))` for a same-Origin HTML request; JSON and no-Origin requests keep the bare 503. The receipt GET still gets 503.
- **Cure 3.** When the report did land, a JSON request gets 201 for admitted or 202 for queued, the same as an ordinary send.

## AST check
- **Base:** 31 functions; only the legacy test changed, as described above.
- **Assertions:** 221 → 226, 0 removed. The five added:
  - `assertEqual(told.status_code, 201, …)`
  - `assertEqual(told.json()['initial_outcome']['initial_disposition'], 'admitted')`
  - `assertEqual(Page(told.text).readonly, [words, CONTACT, ''], 'words proven unsent were dropped')`
  - `assertIn(f'<p>{RESCUE_CLOSED}</p>', told.text)`
  - `assertEqual(Page(told.text).readonly, [], 'a JSON request was given its words')`

## Modules, each run alone on HEAD
| module | result |
|---|---|
| test_fd1c_native_gate | `Ran 25 tests in 57.038s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 21.813s` / `OK` (still `fb3aea824dd8ecfc`) |
| test_api | `Ran 23 tests in 39.605s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 39.826s` / `OK` |
| archmap | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

**Disclosed slip:** I first sent the journey 1, test_api and suite_integrity runs in one tool block, so they may have overlapped on one container (all three passed). I then re-ran each alone; only the solo runs are reported above.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r3 revert --no-edit e6606a2b39acfa5b9fd255a765679bbca3e4462b`

e6606a2b39acfa5b9fd255a765679bbca3e4462b
