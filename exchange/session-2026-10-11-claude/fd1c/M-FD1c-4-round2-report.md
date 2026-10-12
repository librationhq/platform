*Saved verbatim by the orchestrating hand from worker 4937's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:11 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `80ed230a3` over `e31361ace`, tree clean, numstat as the table says, journey 1 unchanged at `fb3aea824dd8ecfc`, `AttemptSent` and the CLOSED exclusion present, both lead sentences present, the Origin list check present.*

# MAKER 4937, round 2: doors 4941 and 4942's advisories cured

All six cures are in one new commit, **`80ed230a396eb2a97f06fe85312e920898ed37c4`**, on top of `e31361ace`. It is local and not pushed. The tree is clean (porcelain lines 0) and the 4937 container count is 0 (12:11 IST by `date`).

Numstat:
- ARCHITECTURE_MAP.md 7/6 (regenerated; `--check` now passes)
- member_front_door.py 29/11
- web_attempts.py 17/9
- test_fd1c_native_gate.py 101/7

**One addition beyond the six cures.** With cure 3 in place, a proven-sent attempt (COMMITTED or CLOSED) that cannot be honoured would have fallen into the bare-503 handler and had its words shown as "unsent". `submit` now raises a new `AttemptSent(Unavailable)` for that case, and the handler answers it with the bare 503. Sabotage S7 removed that handler; the CLOSED witness then failed with `Lists differ: ['The ramp at the east entrance of Loop Ha[101 chars], ''] != []`. Restored, `cmp` 0. A side effect: a proven-sent failure that was an `AuthorityLost` answered 403 and now answers 503. I found that reachable only by tampering with the row.

## Red, then green
- **Red on the tip code** (7 tests): `Ran 7 tests in 17.599s` / `FAILED (failures=7)`:
  - (a) and (b): `AssertionError: '<p>Your draft could not be sent from that page. … send again.</p>' not found`
  - (c): `AssertionError: no logs of level WARNING or higher triggered on packages.spine.api.member_front_door`
  - (e) `(refusal='two Origin headers')`: `AssertionError: 200 != 403`
  - CLOSED witness: `AssertionError: 200 != 503`
  - stopped and database-fault witness, both subtests: `AssertionError: Lists differ: [] != ['The ramp at the east entrance of Loop Ha[111 chars], '']` (the database-fault subtest reads `[108 chars]`)
- **Green:** `Ran 7 tests in 19.191s` / `OK`

## What each cure does
1. **CLOSED counts as sent.** The exclusion now tests `state in ("COMMITTED", "CLOSED")`, and the `AttemptDead` docstring no longer lists CLOSED. Witness: `test_a_closed_attempt_its_cookie_proves_is_not_offered_again`.
2. **Both lead sentences** are pinned word for word in the tests, and the docstrings and comments that quoted the old one are updated.
3. **The bare 503 shows the words read-only** when the request is a same-Origin HTML page. JSON requests and requests with no Origin still get the bare page; witness: `test_a_stopped_authority_or_a_database_fault_keeps_the_words`, including its no-Origin check.
4. **`transport` refuses a request with more than one Origin header.** Witness: a new row in (e)'s matrix.
5. **A failed rescue issuance is logged.** The log line is asserted exactly in (c), and the test checks that no words appear in it.
6. **Correction to my round-1 report** (door 4942's A3). The stopped-authority line was incomplete: a request with no cookie now reads its body and opens a database connection before the lease. Under `stop_and_wait` it used to get 403; it now gets 503.

## Modules on HEAD
| module | rc | result |
|---|---|---|
| test_fd1c_native_gate | 0 | `Ran 23 tests in 57.012s` / `OK` |
| test_journey_1_member_reports | 0 | `Ran 1 test in 20.929s` / `OK` |
| test_api | 0 | `Ran 23 tests in 38.530s` / `OK` |
| test_health_seam | 0 | `Ran 31 tests in 19.823s` / `OK` |
| test_suite_integrity | 0 | `Ran 6 tests in 38.772s` / `OK` |
| test_tenancy_guard | 0 | `Ran 11 tests in 17.514s` / `OK` |
| `tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

## AST inventory of the test module
- **Base tests (410cb41a0):** `base functions: 31; changed or missing in the tree: 0`, and the `Page` class is identical.
- **My round-1 tests, assertions added:** (b) +2, (c) +6, the two new tests +8 and +11.
- **One assertion removed:** in (c), the `assertLess` that located `RESCUE` on the 503 page now locates `RESCUE_CLOSED`, because cure 2 gives that page its own lead.
- Journey 1 is unchanged at `fb3aea824dd8ecfc`.

## Member-facing sentences now in the delta (each beside the DRAFT mark)
- **Fresh form:** "Your draft could not be sent from that page. If you already have a receipt for it, it was received. Otherwise your words are below, unsent: check them and send again."
- **Read-only 503 page:** "Your draft could not be sent from that page, and a new form cannot open right now. Your words are below, unsent. Copy them somewhere safe and send them later from the report page."

Revert: `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r3 revert --no-edit 80ed230a396eb2a97f06fe85312e920898ed37c4`

80ed230a396eb2a97f06fe85312e920898ed37c4
