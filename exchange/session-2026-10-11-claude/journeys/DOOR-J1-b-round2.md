*Saved verbatim by the orchestrating hand from worker 4951's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:08 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed. Its drafted register entry is a draft; the hand assigns the number and writes the entry only when item 2 clears.*

DOOR 4951, round 2. I re-checked `8b2f31ff1`, which is one commit over `76f099ea3`, under ruling 64(b). My answer is **NO: no check is weaker, narrower or bypassable.** I worked read-only. `git status --porcelain --ignored | wc -l` gave `0` both before and after. The container count for 4951 at the end is `0`, and my scratch files are deleted. Clock: 13:07 IST.

**1. The checks, before and after.** I counted the same way as round 1: every call to `assert*` or `fail*` inside each `def test*`, compared as an `ast.unparse` multiset, with helper functions counted separately.
- From `76f099ea3` to the tip:
  - `test_api` goes from 111 to 121 in tests. The helper `_restart_db` stays at 1. Missing at the tip: `[]`. Added: 10.
  - `test_sms_help` stays at 24, and its helper `_assert_card` stays at 18. Nothing was added or removed.
- From main to the tip:
  - `test_api` goes from 86 to 121 in tests, and `_restart_db` from 0 to 1. Missing at the tip: `[]`.
  - `test_sms_help` goes from 23 to 24. Missing at the tip: only `self.assertEqual(response.status_code, 500)`.
- **The three removed lines** are the STOP/START test's `got = {...}` dict comprehension. It is re-added unchanged inside a new `with self.assertLogs(level="DEBUG")` block, now wrapped over four lines. They contain no assertion and no condition on one, and the `for ... got.items()` assertions that follow are unchanged.

**2. Whole modules, worker 4951:** `test_api` gave `Ran 29 tests in 43.063s OK`. `test_sms_help` gave `Ran 4 tests in 18.712s OK`.

**3. The new checks.** I applied each sabotage to a scratch copy of the tip and restored the file after each run (sha256 equal every time).
- **Log-number refusals bite.**
  - Logging `body.from_number` on the report outage fails line 629: `'15550149' unexpectedly found in 'DEBUG:...`.
  - The same on the consent outage fails line 812: `'15550141' unexpectedly found in ...`.
- **The `IntegrityError` boundary test bites.**
  - Widening the web route's catch to `Exception` fails line 705: `503 != 500 : {"detail":"The report could not be recorded right now; nothing was saved. ...`.
  - Widening the SMS route's catch fails line 706: `503 != 500 : {"reply":"If this is an emergency, ...`.
- **The SMS after-save witness proves the guard.** Deleting `if out is not None: raise` from the SMS route fails line 684: `503 != 500`. The maker's run against `76f099ea3`, which had no guard, failed the same way. It does not pass without the guard.
- **The OpenAPI contract pin checks the whole sentence word for word**, typed in the test independently of `SMS_REPLY_CONTRACT`. It checks that the sentence appears within the 503 description, and within the route's description after whitespace is normalised. Changing "the standing 911 line" to "the 911 line" in the docstring alone fails line 551. It does not pin where the sentence sits, or that the description holds nothing else (A2).

## BLOCKING
**None.**

## Advisory
- **A1. Two new checks are narrower than they look.**
  - The log refusals catch only the digits written exactly as sent. A number logged with separators (for example `555-0149`) would pass.
  - The `IntegrityError` test checks only the status code. A 500 that carried the "nothing was saved" reply would pass it.
- **A2. The contract pin checks that the sentence is present, not the exact text around it.** Both checks are substring checks. The docstring copy is typed separately from `SMS_REPLY_CONTRACT`, so the test holds the two copies together.
- **A3. Round 1's A1–A3 still stand.**
  - Three existing assertions follow the `SMS_EMERGENCY_REDIRECT` constant.
  - The "no row once the server is back" guards have no reachable red.
  - The "Nothing was saved." wording ignores the case where a commit's answer was lost after it landed.

## Could not verify
- Python 3.12 (the version CI runs).
- Door 4950's verdict.

```
## 32 · 2026-10-11 — the HELP outage witness expects the intake doors' 503 and its whole reply; five witnesses pin the outage, the class boundary, the after-save 500 and the reply contract (J1 intake doors; witness 4936 P1-a, P2-b, P3; door 4950 A1–A3, A6; rulings 64 and 89)

- **What changed:** `test_sms_help.py` (+6 −1, `76f099ea3`): `assertEqual(response.status_code, 500)` → `503`, plus an exact whole-reply assertEqual; `_reports(...) == []` kept. `test_api.py` (+285 −3 over main): seven witnesses (outage both doors, after-save on both doors, row-shaped error, invisible body, tripwire reply, STOP/START outage), log-number refusals, the OpenAPI contract pin; the −3 is one comprehension moved into an assertLogs block.
- **Why:** with the database down both doors answered 500 and the SMS sender got no 911 line; the old HELP expectation pinned that defect.
- **Control, red first:** tip test against main's product: `FAILED (failures=12)`; against `76f099ea3`: `FAILED (failures=2)` (lines 550, 684). Door 4951's sabotages: HELP 200/500/other body/saved → lines 120/120/121/126; SMS guard removed → 684; catches widened → 705, 706; number logged → 629, 812; contract word changed → 551.
- **Checks before and after** (calls named assert*/fail* in def test*, by ast.unparse multiset, helpers apart): test_sms_help 23 → 24 (+ _assert_card 18 → 18), one base statement changed; test_api 86 → 121 (+ _restart_db 0 → 1), none changed. Bypass door 4951: NO.
- **Disclosed ceilings:** door 4951 round 1 A1–A3 and round 2 A1–A2; a lost-commit answer may have landed (ponytail:).
- **Doors:** ordinary 4950; bypass 4951 (SAFE).
- **Revert:** git revert the landed commits newest first; reverting the HELP test alone re-reddens it against the cure.
- **Digest:** the next digest after the landing.
```

SAFE
