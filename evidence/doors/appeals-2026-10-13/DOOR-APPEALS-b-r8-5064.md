*Saved verbatim by the orchestrating hand from door 5064's round-8 SubagentHandback message (DOOR-APPEALS-b round 8 under §4.8b, the ruling-64(b) and ruling-123 door over the appeals' round 9, `f96b80351..3ccfd87c5`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:48 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064, round 8 (under §4.8b): ruling-64(b) and ruling-123 door over the appeals' round 9, `f96b80351..3ccfd87c5` (`claude/appeals-recut-4976`)

I am worker 5064, report-only. I built none of this and edited, committed, pushed and fetched nothing in W or any repository. Writes went only to my exports and `<scratchpad>/5064/r8/`. Clock (`date`, IST): started Tue Oct 13 17:39:54, closed 17:47:54.

**Verdict: SAFE, and RULING 123: NO.** No blocking finding.
- My round-7 A1 is cured: D5 now turns the new closed-card case red.
- The new catch keeps her guidance on a database fault and leaves the card where a failed member-page callback leaves it.
- One advisory: the catch logs nothing, so a seal that fails every time on this route would go unnoticed.

## Opening (measured)
- **W at start and close:** HEAD `3ccfd87c57c1a5c38475c85ae5f15911a440f864`, porcelain 0 lines.
- **The round:** 4 commits (`8c54027eb`, `933187945`, `805692e93`, `3ccfd87c5`). Numstat matches the hand's line by line: 4 files, +126 −3.
- **Containers named 5064:** 0 at start and 0 at close.
- **Exports**, each `git archive … -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`:
  - `3ccfd87c5` (the tip) and `f96b80351` (round 8). `ls …/sheets` answered "No such file" for both.
  - An indexed copy of the tip: 1,781 files, 0 walled names.
- **Close:** all of it is deleted (`ls` answers "No such file or directory").
- **No receipt printed:** across my 10 logs this round, the count of 43-character receipt-shaped runs is **0**.
- **Read whole:** the maker's round-9 report, every round-9 diff, and the register's 42 added lines.

## 1. My round-7 A1 is cured
- **The case.** The closed-card case added to `test_an_EMERGENCY_from_her_receipt_PAGE…` asserts:
  - the deflection page, byte for byte;
  - her receipt absent from the page;
  - `[(0, 'closed_not_campus/none')]`.
- **D5 re-driven** (a seal inserted on the callback's 409), test_appeals: **RED** on 2 tests.
  - `AssertionError: Lists differ: [(1, 'closed_not_campus/none')] != [(0, 'closed_not_campus/none')]`.
  - The seal-fault witness also fails, on D5's extra connection: `3 != 2 : the seal's connection was not tried`.
  - Restored, `cmp` 0.

## 2. How far the catch reaches (`except (HTTPException, psycopg.Error)` around `deflection_rendered`)
- **The maker's witness bites.** With the catch narrowed back to `HTTPException` (N1): **RED**, `test_a_FAULT_before_the_SEAL…`, `Tuples differ: (500, 'Internal Server Error') != (200, "<!doctype html>…")`.
- **My own faults** (`drive_fault.py`, at the tip; the outcome columns are appeals, seals and overlay):

| fault | answer | (appeals, seals, overlay) | warnings logged |
|---|---|---|---|
| (A) a **real** `CheckViolation` (an `IntegrityError`): a CHECK added to my own test database refuses the seal literal | 200, the deflection page | `(1, 0, 'engaged')` | **none** |
| (A′) the same fault through the member page's own callback | 500 | — | — |
| (B) a `ProgrammingError` shape (`UndefinedColumn`) raised by the seal | 200, the deflection page | `(1, 0, 'engaged')` | **none** |
| (C) a plain `TypeError` (a code bug, not a database fault) | 500, not caught | `(1, 0, 'engaged')` | — |

- **Is `psycopg.Error` too wide? It is wide, and it is silent.**
  - It swallows integrity and programming errors as well as connection faults, and nothing is logged.
  - The route's other database catch, a few lines above, logs "receipt door: the contest failed".
  - The swallowed state is honest for her (below). But a constraint or schema change that broke every seal on this route would leave every emergency from her page engaged, unsealed and untaken by the sweep, and nothing would say so. See A1.
- **Did it swallow a refusal?** No.
  - Before this round, these faults surfaced as a 500, which is an error, not a refusal, and cost her the guidance.
  - The callback's own refusals (404 and 409) were caught before and still are.
  - A code bug (C) still surfaces as a 500.
- **Is `[(1, 0, 'engaged')]` honest for her? Yes.**
  - Her appeal is filed, and the page's "We received what you said, and the campus will see it too." is true.
  - The card is in the state a member page whose callback failed leaves: ruling 246's lane, which J6's pass 1c would close. That pass is unlanded and was not driven.

## 3. Nothing weakened (rulings 64(b)/89)
- **test_appeals:** 196 → 203 by my walk (the maker counts 193 → 200; my walk counts a few more site kinds, a constant offset). **None removed and none narrowed.** The 7 added are exactly the note's seal-fault four and closed-card three. It is the only test file touched (`--name-status` lists `M test_appeals.py` alone).
- **The register.**
  - Append-only: numstat `42 0`. MB-1's register (221,639 bytes) and round 8's (296,327 bytes) are byte prefixes of the tip's (`cmp` 0, 0).
  - The round-9 note quotes 5063's "**Verdict: SAFE. My round-6 B1 is cured.**" and my "**Verdict: SAFE, and RULING 123: NO.**", each found verbatim in the saved reports (`grep -c -F` = 1 each).
  - It names every change before → after, every red and the D5 drive.
  - Its revert line matches `rev-list` (diff rc=0).
- **The A2 line.** It is one docstring sentence in `receipt_door.py`, words only, and matches the note: "the seal records that the deflection was SENT, not that she saw it".

## 4. Ruling 123
- **Bound files:** the delta ∩ the 14 bound files = `[]`.
- **SEALED:** the delta ∩ `SEALED` (12 entries) = `[]`.
- **check_source:** `PASS: 14 files, required_ids 6 reviewed_base ac26388c`.
- **Journey 1's sha256:** `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d`, unchanged.

**RULING 123: NO.** My round-7 NO stands: no bound byte moved.

## 5. Modules (`SPINE_TEST_WORKER=5064`, one per call)

| module | result |
|---|---|
| test_appeals | `Ran 42 tests in 44.033s` / OK |
| test_member_door | `Ran 6 tests in 22.942s` / OK |
| test_journey_1_member_reports | `Ran 1 test in 35.379s` / OK |
| test_deflection_channel | `Ran 12 tests in 28.953s` / OK |
| test_api | `Ran 23 tests in 49.650s` / OK |
| test_suite_integrity | `Ran 6 tests in 42.899s` / OK |
| test_stranger (indexed copy) | `Ran 34 tests in 6.727s` / OK |

- **The person-data guard** (`pii.non_fictional_pii`, path by path, no exemption) over `f96b80351..3ccfd87c5`: 4 paths, **126 added lines**, findings `[]`.

## BLOCKING
**None.**

## Advisory
- **A1. The seal's catch is wide and silent.**
  - Measured: a real `IntegrityError` (`CheckViolation`) and a `ProgrammingError` shape on the seal are both swallowed with **no warning logged**.
  - Her guidance is right and the card's state is honest, but a seal broken by a constraint or schema change would stop every emergency on this route from being swept, and nothing would show it.
  - Two cures, the hand's to choose:
    - log a warning, as the sibling catch already does;
    - or catch only `psycopg.OperationalError`, letting integrity and programming errors surface while she still gets the page.

## Could not verify
- **A real connection drop:** both my faults and the maker's were made in-process, not by killing the database.
- **J6's pass 1c:** whether it would take the engaged, unsealed card. It is unlanded and was not driven.
- **Other oracles:** CI's Python 3.12 (everything here ran on 3.14.3), the full oracle and a real browser.
- **Door 5063:** I have not seen its report over this delta.

SAFE
