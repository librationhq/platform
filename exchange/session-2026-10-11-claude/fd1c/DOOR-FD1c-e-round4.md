*Saved verbatim by the orchestrating hand from worker 4941's fourth SubagentHandback message, round 4 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:14 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed. Its drafted register entry is a draft; the hand assigns the number and writes the entry only when item 2 clears.*

# DOOR 4941, round 4: `e6606a2b3` over `217e84054`

**Verdict: SAFE.** The one base-test edit is only a `with self._admitting():` wrapper. It removes the module's order dependence and weakens nothing the test witnesses. The three earlier advisories are cured, and all six modules plus archmap are green on the tip. The register entry the hand owes for the base-test edit is drafted at the end.

**Tree:** HEAD `e6606a2b39acfa5b9fd255a765679bbca3e4462b`, `0` porcelain lines before and after. Numstat 3/2, 9/3, 7/0, 56/34, as stated.

**Method:** probes on a `git archive` copy of the tip, with `PYTHONPATH` set as before.

## 64(b)
- **Assertions, before and after.** I counted every `self.assert*(…)` call, compared as a multiset of source text. Base and tip carry the same three:
  - `assertEqual((web.status_code, web.json()['disposition']), (200, 'admitted'))`
  - the same check for `sms`
  - `assertEqual(self._counts()[0], reports + 2)`
  - The multisets are identical (`True`).
- **AST check:** `r4 body = one With: True | wrapper: self._admitting() | inner body identical to base body: True | base statements: 3`.
- **Does the wrapper hide anything the test used to catch?** No.
  - The premise is exercised at `ordinary_receipt_transaction(conn, drain=True)`, which runs on entry whatever the cap.
  - Sabotage: `_join_drain_operation` re-raises (the stopped authority blocks legacy intake). The wrapped test fails: `ERROR: test_web_authority_stopped_legacy_reports_still_land` / `FAILED (errors=1)`, then `restored-identical: True`.
  - The raised cap also makes the opportunistic drain run (`headroom = cap - landed > 0`), so it adds coverage rather than hiding it.
  - What the cap used to "catch" was only the module's own earlier load.
- **Order runs, with the shared window measured just before the test:**

| order | window before the test | result |
|---|---|---|
| default | `22 of base cap 20` | `Ran 25` / `OK` |
| reversed | `0` | `Ran 25` / `OK` |
| report-landing tests first | `22` | `Ran 25` / `OK` |

- **The wrapper is load-bearing.** With it made a no-op in default order: `AssertionError: Tuples differ: (200, 'queued') != (200, 'admitted')` / `FAILED (failures=1)`.
- **Renames reverted:** the two witnesses carry `4e86bebaa`'s names again (`test_a_received_report_…`, `test_a_commit_time_error_…`). The `ponytail:` comment count is `0`.

## 2. Words proven unsent at a failed commit
The commit fault was driven with the report not landing:
- **Page request:** `status=503 closed_lead=True readonly=3 words_back=True row=ISSUED delta=0`.
- **JSON:** `503 closed_lead=False readonly=0 words_back=False`.
- **No Origin:** the same as JSON.

Three reflection payloads, through `readonly_words`, which uses `escaped(value)` (`member_front_door.py:277`):
- Each: `readonly_roundtrip=True raw_script=False raw_img=False raw_close_textarea=3 forms=0`.
- The 3 `</textarea>` tags are the boxes' own; the payload's `</textarea>` came back escaped.
- GET receipt still answers 503 for an ISSUED attempt: `AttemptUnsent` is an `Unavailable`, which `report_receipt`'s `except Exception` catches.

## 3. A landed JSON answer
- **Admitted:** `status=201 initial_disposition=admitted row=COMMITTED reports_delta=1`.
- **Queued** (cap 0): `status=202 initial_disposition=queued row=COMMITTED reports_delta=0`.

## 4. AST comparison of the test module
- **Base:** 31 methods. The only one changed is the legacy test, by the wrapper alone. `Page` is identical.
- **Assertions:** `221 -> 226`, removed `0`, added `5`.
- **Caveat on my definition:** two round-3 assertions, `readonly == []` and `assertNotIn("unsent", …)`, now sit under `if landed:`. They no longer apply to the not-landed case. That narrowing is the change you asked for (A2), not a loss.
- **Journey 1:** `fb3aea824dd8ecfc…`.

## 5. Modules on the tip
| run | result |
|---|---|
| test_fd1c_native_gate | `Ran 25 tests in 53.880s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 20.959s` / `OK` |
| test_api | `Ran 23 tests in 39.337s` / `OK` |
| test_health_seam | `Ran 31 tests in 18.836s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 39.614s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 18.033s` / `OK` |
| archmap `--check` | `byte-equal to regeneration` |

## BLOCKING
**None.**

## Advisory
- **A1. A third-door bypass report is still owed.** I answer 64(b)'s question here as an ordinary door. Ruling 64 asks for a door of a different vantage, so the hand should still dispatch one. I made none of these bytes.

## Could not verify
- Behaviour under Python 3.12, and the window on CI.
- End state: container count for 4941 `0`, scratch deleted (`0`), tree `0` lines (13:13 IST).

## Drafted register entry (number left to the hand)
```
## NN · 2026-10-11 — FD1c's legacy-intake witness raises the damper's admission limit for itself, so its verdict no longer depends on how many reports the module landed before it (FD1c option 2, round 4; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_fd1c_native_gate.py`, `test_web_authority_stopped_legacy_reports_still_land`: its three base statements are wrapped, unchanged, in `with self._admitting():`, which patches `damper.ADMISSION["unverified_per_window"]` to 1000 for the test. The AST of the inner body is identical to `410cb41a0`'s, and the test's three assertions are unchanged. Commit `e6606a2b3` on `claude/fd1c-python-4937`, by maker 4937.
- **Why:** the damper's 20-per-60 s window is shared across the module's run. Door 4941 measured 19 of 20 before the test at `217e84054` and 22 at `e6606a2b3`'s default order. With the wrapper made a no-op it fails `(200, 'queued') != (200, 'admitted')`. Every other report-landing test in the module already raises the limit for itself.
- **Checks before and after:** the same three assertions. The premise (a stopped web authority does not block legacy intake) still bites: with `_join_drain_operation` sabotaged to re-raise, the wrapped test errors. Reversed and report-landing-first orders pass. Bypass answer: owed to a third door of different vantage (ruling 64).
- **Doors:** ordinary door 4941 (round 4), SAFE; third door: owed.
- **Revert:** `git revert` of the landed commit together with the unit. Reverting the wrapper alone re-reddens the module in default order (the control above).
- **Digest:** the next digest after the landing.
```

SAFE
