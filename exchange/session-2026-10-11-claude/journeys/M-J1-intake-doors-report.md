*Saved verbatim by the orchestrating hand from worker 4943's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:17 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `a2620883b` on `claude/j1-intake-doors-4943` over `a2eed0dfb`, tree clean, the redirect constant now the one sentence (its dropped clause "Your report was still received." is quoted in no ruling and the constant has one caller, the tripwire reply), not pushed.*

MAKER 4943: I made the change and committed it locally as `a2620883b` (not pushed). It cures all three defects, but one existing test now fails and I left it alone: `test_sms_help` still expects the old 500.

**Base and branch.** Built on `a2eed0dfb`, branch `claude/j1-intake-doors-4943`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/j1-intake-doors-4943`.

**Files** (numstat, line count, sha256 first 16 hex):
- `packages/spine/api/app.py`: +164/−73, 1761 lines, `dbefedc8c9e480c0`
- `packages/spine/tests/test_api.py`: +151/−0, 806 lines, `d7250c933a22866f`
- `ARCHITECTURE_MAP.md`: +2/−1, 1619 lines, `3f643b81f202da2a`

**Witnesses, red against the unchanged code** (`FAILED (failures=8)`):
- Stopped database: `AssertionError: 500 != 503 : Internal Server Error`
- Empty bodies: six subtests, each `AssertionError: 500 != 422 : Internal Server Error` or `500 != 400`
- Tripwire reply: `AssertionError: {'rep[104 chars] was still received. Your report was received.[52 chars]True} != {'rep[104 chars] was received.', ...`
- A fourth witness passes on the old code by design. It checks that a report that did save is never told "nothing was saved"; sabotage S6 is its red.

Green: `Ran 4 tests in 17.646s` / `OK`.

**Sabotages** (each applied, run, then app.py restored and confirmed byte-equal):
- S1a, web door back to 500: `test_api.py` line 607, `AssertionError: 500 != 503 : Internal Server Error`
- S1b, SMS door back to 500: line 609, same message
- S2, 911 line dropped: line 610, `{'reply': 'Your message could not be recorded right [59 chars]es.'} != {'reply': 'If this is an emergency, call 911 or camp[146 chars]es.'}`
- S3a, body echoed in the web reply: line 608, `...campus safety now.j1-dead-web The Loop Hall lift is stuck.'} != ...`
- S3b, body logged at DEBUG: line 617, `'j1-dead' unexpectedly found in '...DEBUG:packages.spine.api.app:body: j1-dead-sms ...'`
- S4, empty-body check removed: line 676, six failures, `500 != 422` and `500 != 400`
- S5, "received" twice restored: line 692, the same failure as the tripwire red
- S6, catch widened past the submit: line 650, `AssertionError: 503 != 500 : {"detail":"The report could not be recorded right now; ..."}`

**Whole modules:**
- `test_api`: `Ran 27 tests in 38.382s` OK
- `test_health_seam`: `Ran 31 tests in 18.363s` OK
- `test_damper`: `Ran 57 tests in 24.499s` OK
- `test_journey_1_member_reports`: `Ran 1 test in 20.595s` OK
- `test_suite_integrity`: `Ran 6 tests in 38.481s` OK
- `test_tenancy_guard`: `Ran 11 tests in 17.320s` OK
- `test_sms_inbound`: `Ran 13 tests in 16.511s` OK
- `test_deflection_channel`: `Ran 12 tests in 16.622s` OK
- `test_overlay_release`: `Ran 11 tests in 33.374s` OK
- `test_sms_help`: `Ran 4 tests in 17.158s` / `FAILED (failures=1)`: `AssertionError: 503 != 500`

- **Architecture map:** drifted (`495` to `496 public symbols`, the new `SmsUnrecorded` model). I regenerated it and the check now prints `byte-equal to regeneration`.
- **Assertion inventory on `test_api.py`:** base 86, now 107; 0 base assertions changed or removed; 21 added.
- **Housekeeping:** container count for 4943 is 0; `git status --porcelain --ignored` is 0 lines. No file in `tools/stranger_sources.json` was touched. Local Python is 3.14.3; CI runs 3.12; nothing ran on 3.12.

**Sentences a member now sees:**
- SMS 503 reply: "If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your message could not be recorded right now; nothing was saved. Please send it again in a few minutes."
- Web 503 detail: "The report could not be recorded right now; nothing was saved. Please try again in a few minutes. If this is an emergency, call 911 or campus safety now."
- `SMS_EMERGENCY_REDIRECT` loses "Your report was still received.", so the tripwire reply now says "received" once.

**What I did differently, and why:**
1. **The failing HELP test.** `test_sms_help.py:120` asserts `status_code, 500` for a database failure on HELP, which is exactly what P1-a cures. Changing it is a base-assertion change the brief forbids, so I left it. The one-line fix is `500` to `503`, optionally with an assertion on the whole reply. Your decision.
2. **The web door's empty-body refusal is its existing 422**, not 400. The OpenAPI test already declares that 422 with its fixed sentence; SMS gets the 400.
3. **Worker versus door.** The worker looks at whether the connection is still alive, because it is deciding whether to reconnect. That doesn't matter at the door. The door only decides what the member is told, and `submit_report` writes in one transaction, so any `WORLD` error up to and during the save means nothing committed. What does matter is placement: a failure after the save stays a 500 (the `out is not None` guard, witnessed by S6).
4. **Limits I marked with `ponytail:` comments.** If the connection drops during the save itself, nobody can tell whether it landed: the member is told nothing was saved, so the worst case is a duplicate report, never a lost one. The upgrade is an idempotency key. The after-the-save 500 is the second limit.
5. **Additions the brief didn't ask for:**
   - The 503 is declared in OpenAPI on both routes (new `SmsUnrecorded` model, asserted in the test).
   - One warning log line names the exception class only.
6. **Promises kept as they were:**
   - An SMS refused for an empty body still gets no reply, as the route's docstring says; I added that case to its list.
   - STOP and START are untouched and, from reading the code (not driven), still answer 500 with the database down.
7. **Extra module runs.** I ran `test_tenancy_guard` because SQL lines were re-indented, and four SMS modules that use the changed constant.
8. **Test command.** The brief's command fails as written with `ModuleNotFoundError: No module named 'packages'`, because `-P` drops the current directory from the import path. I added `PYTHONPATH=<worktree>`.
9. **Not checked:** how `web/src/ReportPage.tsx` shows a 503. I didn't change the web.

**Revert:** `git branch -D claude/j1-intake-doors-4943` (it hasn't landed), or `git revert a2620883b` on any branch that carries it.

a2620883ba182de7adae82df265cbb4d274968d6
