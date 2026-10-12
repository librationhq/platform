*Saved verbatim by the orchestrating hand from worker 4951's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:41 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed. Its drafted register entry is a draft; the hand assigns the number and writes the entry only when item 2 clears.*

DOOR 4951, the bypass door under ruling 64(b), reviewing `claude/j1-intake-doors-4943` at `76f099ea3`, which sits on main `a2eed0dfb`. My answer is **NO: no check is weaker, narrower or bypassable.** I edited nothing in any checkout. `git status --porcelain --ignored | wc -l` gave `0` both before and after. The container count for 4951 at the end is `0`. Scratch files are deleted (count `0`). Clock: 2026-10-11 12:40 IST.

**1. The checks, before and after.** What I counted: every call to an attribute whose name starts with `assert` or `fail`, found by `ast.walk` inside each `def test*`. I printed each one with `ast.unparse` and compared base against tip as multisets. Calls inside other functions (helpers) are counted separately.
- `test_sms_help`: the tests go from 23 to 24 calls. The helper `SmsHelp._assert_card` stays at 18, so the total goes from 41 to 42.
  - Missing at the tip: `self.assertEqual(response.status_code, 500)`.
  - Added: `self.assertEqual(response.status_code, 503)` and the whole-reply `assertEqual`.
- `test_api`: the tests go from 86 to 111 calls. The helper `ApiSliceTest._restart_db` goes from 0 to 1 (its `self.fail(...)`), so the total goes from 86 to 112.
  - Missing at the tip: `[]`. Added: 25.
  - Numstat for the file is `223 0`.
- Test methods: `test_api` goes from 23 to 28 and `test_sms_help` stays at 4. Skip or expectedFailure markers: 0 before and after.
- This confirms the maker's claim: exactly one statement changed, and none in `test_api`.

**2. The HELP assertion (500 → 503).** On main the test is named `test_a_database_failure_is_not_a_successful_HELP_reply`. The module docstring names the failure mode it guards: "a storage failure is masked by a success reply". I drove the tip's test against the tip's product with each sabotage below, restoring the file after each one (sha256 equal to the tip's every time):
- control: `OK`
- answer is 200: `test_sms_help.py` line 120 fails, `AssertionError: 200 != 503`
- answer is 500: line 120 fails, `500 != 503`
- 503 with another body: line 121 fails, `{'reply': 'Service unavailable.'} != ...`
- 503 that says "still received": line 121 fails
- correct 503, but the HELP saved over a direct connection anyway: line 126 fails, `Lists differ: [(UUID(...` (a database-generated id) `!= []`. So the `_reports(...) == []` check still bites.

Every product that passed main's test now fails the tip's. The only product the tip accepts is a fixed 503 that says nothing was saved. The check is stricter.

**3. The new tests in `test_api`.** I ran the tip's tests against main's product: `Ran 28 tests`, `FAILED (failures=12)`.
- The stopped-database test fails at line 607, `500 != 503`.
- The STOP/START test fails 4 subtests at line 757, `500 != 503`.
- The invisible-body test fails 6 subtests at line 676, `500 != 422` and `500 != 400`.
- The tripwire test fails at line 692.
- The after-the-save test passes on main, as the maker said it would. With the `if out is not None: raise` guard deleted (sabotage S6) it fails at line 650, `503 != 500`.

None of them is tautological. The after-the-save test is a guard, and S6 is the one way it can go red.

**4. Bypass.**
- I listed the 15 test files that post to `/api/reports` or `/webhooks/sms/inbound`. Every status assertion on those routes compares for an exact code (200, 422 or 400).
- The only loose status assertions in the tests are on console, health and capture routes: `test_health_seam:621`, `test_reason_visible:1342`, `stranger_capture.py:309`.
- The existing `_conn` patches (`test_api:467`, `test_sms_inbound:300`) only wrap the real function and expect an exact 400 or 422.
- No test that requires a saved row can now pass on a 503.
- The tripwire reply's `startswith` check (`test_journey_1_member_reports.py:446-447`) has unchanged text, but its constant lost the defective sentence (see A1).
- The OpenAPI assertion pins only the schema reference. The wire bodies, `{"detail"}` and `{"reply"}`, match `Refusal` and `SmsUnrecorded`.

**5. Stopping the database.** Each witness registers `addCleanup(self._restart_db)`, and `_restart_db` runs `docker start` and retries until the database answers. The port is fixed (`PORT = 5501 + WORKER`). The `spine.member_contacts` row the STOP/START test inserts is never cleaned up, but only that test reads it. Two runs one after the other (worker 4951): `Ran 28 tests in 38.512s OK`, then `Ran 28 tests in 38.241s OK`. `test_sms_help`: `Ran 4 tests in 18.602s OK`.

## BLOCKING
**None.**

## Advisory
- **A1. Three existing assertions build their expected text from `SMS_EMERGENCY_REDIRECT`, so they changed without any test diff.** They are at `test_journey_1_member_reports.py:447`, `test_deflection_channel.py:82` and `test_overlay_release.py:359`. The statement enumeration cannot see this.
  - The journey's prefix check is now shorter by the sentence that was the defect.
  - The whole reply is pinned more tightly than on main by the new literal. Putting the doubled sentence back (P3) turns `test_api.py:692` red.
- **A2. The "no row once the server is back" assertions (stopped-database test and STOP/START test) cannot go red while the server is stopped.** They are guards, not witnesses. Harmless.
- **A3. Two product sentences claim slightly more than the code delivers (for door 4950).**
  - `Refusal`'s docstring says "one sentence, no piece of the input" (`app.py:51`), but the web 503 detail is three sentences.
  - The 503 description "Nothing was saved." is unconditional, while both routes' `ponytail:` comments admit that a commit whose answer was lost may have landed.
- **A4. Two figures differ from the record.**
  - The net numstat for `app.py` from main to the tip is `192 80`. The brief's +195/−83 is the sum of the two commits.
  - The maker's round-2 "107 before" is counted over `a2620883b`, not main.
- **A5. "S6 is the only thing that reddens it" is not established.** I established only two things: the after-the-save test passes on main, and S6 turns it red.

## Could not verify
- Python 3.12: I recorded no version for my runs.
- I did not run the three tests built from the constant under P3; that they would follow it is read from the code.
- Door 4950's verdict.

```
## 32 · 2026-10-11 — the HELP outage witness expects the 503 the intake doors now answer, and its whole reply (J1 intake doors; witness 4936 P1-a; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_sms_help.py` (+6 −1, `76f099ea3`), `test_a_database_failure_is_not_a_successful_HELP_reply`: `self.assertEqual(response.status_code, 500)` → `503`, plus an exact `assertEqual` on the whole reply (redirect first, "nothing was saved"); `_reports("+15550163") == []` kept. `test_api.py` +223 −0: five witnesses.
- **Why:** witness 4936's P1-a — with the database down both doors answered 500 and the SMS sender got no 911 line; the cure answers 503 with fixed replies, so the old expectation pinned the defect.
- **Control, red first:** on `a2620883b` the HELP test failed `AssertionError: 503 != 500`; tip test against main's product: `FAILED (failures=12)` (`500 != 503`, `500 != 422`/`400`, the doubled reply). Door 4951's sabotages: 200 → `200 != 503`; 500 → `500 != 503`; other body → line 121; a saved HELP → line 126 `Lists differ`.
- **Checks before and after** (calls named `assert*`/`fail*` inside `def test*`, by `ast.unparse` multiset; helpers apart): test_sms_help 23 → 24 (+ `_assert_card` 18 → 18), one base statement changed; test_api 86 → 111 (+ `_restart_db` 0 → 1), none changed. Bypass door 4951: NO.
- **Disclosed ceilings:** three assertions follow `SMS_EMERGENCY_REDIRECT` (door 4951 A1); the "no row" guards have no reachable red (A2); a lost-commit answer may have landed while told nothing was saved (`ponytail:` in app.py).
- **Doors:** ordinary 4950; bypass 4951 (SAFE).
- **Revert:** `git revert` the landed commits newest first; reverting the test alone re-reddens it against the cure.
- **Digest:** the next digest after the landing.
```

SAFE
