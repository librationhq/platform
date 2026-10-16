*Saved verbatim by the orchestrating hand from door 5064's round-7 SubagentHandback message (DOOR-APPEALS-b round 7 under §4.8b, the ruling-64(b) and ruling-123 door over the appeals' round 8, `82fb510fa..f96b80351`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:29 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064, round 7 (under §4.8b): ruling-64(b) and ruling-123 second door over the appeals' round 8, `82fb510fa..f96b80351` (`claude/appeals-recut-4976`)

I am worker 5064, report-only. I built none of this and edited, committed, pushed and fetched nothing in W or any repository. Writes went only to my exports and `<scratchpad>/5064/r7/`. Clock (`date`, IST): started Tue Oct 13 13:02:16, closed 13:28:19.

**Verdict: SAFE, and RULING 123: NO.** My round-6 B1 is cured.
- **The cure.** An emergency written into her receipt page now gets the §5.8 deflection page and one render seal, and the next sweep takes the card. A queued one is told honestly that it waits in line, and nothing is sealed.
- **Nothing weakened.** No assertion was removed, and both witnesses for my round-6 A1 and A2 turn red when sabotaged.
- **Advisories.** One sabotage of my own passes green (A1); two design notes follow it.

## Opening (measured)
- **W at start and close:** HEAD `f96b803518c8f537255e6c7faa03723453ac3af2`, porcelain 0 lines.
- **The round:** 3 commits (`01e50ae6c`, `8e83f662e`, `f96b80351`). Numstat matches the hand's line by line, 7 files, +291 −9. 0 changed paths are walled.
- **Containers named 5064:** 0 at start and 0 at close.
- **Exports**, each `git archive … -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`:
  - `f96b80351` (the tip) and `82fb510fa` (round 7). `ls …/sheets` answered "No such file" for both.
  - An indexed copy of the tip: 1,781 files, 0 walled names.
- **Close:** all of it is deleted (`ls` answers "No such file or directory").
- **No receipt printed:** across my 19 logs this round, the count of 43-character receipt-shaped runs is **0**.
- **Read whole:** the maker's round-8 report and every round-8 diff.

## 1. Is B1 cured? Yes, for the case I refused.
- **The maker's bites, reproduced** (test_appeals, each restored, `cmp` 0):

| id | sabotage | result |
|---|---|---|
| B1a | the `deflection_rendered` call removed | **RED**: `test_an_EMERGENCY_from_her_receipt_PAGE…`, `Lists differ: [(0,)] != [(1,)]` |
| B1b | a queued alarm told "received" | **RED**: `test_a_QUEUED_emergency…`, `…p>We received what you said… != …p>We saved what you said, but it is still wait…` |

- **The cure, driven at the tip** (`drive_r7.py`; columns: page, card (base, overlay), seals, appeals):

| case | result |
|---|---|
| (1) the same emergency posted twice | both 200, deflection page, "received". Card `('received', 'contact_attempted')`, **1 seal**, 1 appeal (the identical alarm collapses). It is idempotent. |
| (2) a different emergency on that `contact_attempted` card | deflection page, seals stay **1** (the callback's dedup), appeals 2 |
| (2b) an emergency on a card set to `contact_attempted` with no seal | deflection page, **1 seal** (that render is real) |
| (3) an emergency on a `closed_not_campus` card | deflection page, "received". Card stays `('closed_not_campus', 'none')`, **0 seals**, 1 appeal stored. The 409 path seals nothing, as claimed (but see A1). |
| (4) on a full window: the form, the JSON door's contest, and an emergency report | form → deflection page, "waiting in line"; JSON → `queued True`; report → `queued True` |
| (4) the drain, then one sweep | all three cards `('received', 'engaged')`, 0 seals, **none taken**. (1)'s card **is** taken. |

- **What (4) means.** The queued lane is measured parity across the form, the JSON contest and a queued emergency report: ruling 246's lane, as the maker says (A3).
  - The person sees the deflection words once, on the queued page at submission.
  - Her receipt page after the drain does not show them (False).

## 2. Nothing weakened (rulings 64(b)/89)

| module | my count | maker's count | removed | added |
|---|---|---|---|---|
| test_appeals | 178 → 196 | 176 → 193 | none | 18 by my walk |
| test_member_door | 56 → 56 | 55 → 55 | none | none (data only) |
| journey 1 | 123 → 123 | 123 → 123 | none | none |

- **test_appeals.** My walk also counts the nested `raise AssertionError` in `no_connection`, which explains the one extra; the maker counts 17. No assertion was narrowed: all are new.
- **test_member_door.** M6's word list gains exactly five strings: `DEFLECTION_HEADING`, the two `DEFLECTION_SAYS`, `CONTEST_RECEIVED` and `CONTEST_QUEUED`. They are the deflection page's words and its two last lines. The assertion is unchanged; it applies to more strings, so its reach grows.
- **The struck `ponytail:`** read: "an emergency-worded contest filed here is answered with her page, whose safety line leads with 911; no §5.8 deflection renders or seals here, so its held card waits for pass 1c (J6, unlanded; ruling 246's lane), as a queued contest's does. A rendered deflection on this route is the upgrade."
  - The cure retires it: the behaviour changed (§1, cases 1–3).
  - The replacement text keeps the queued case named honestly, as ruling 246's lane. The comment was not simply deleted.
- **The witnesses build their expectations independently.** `_deflection` writes the page's words out literally, not from the renderer, and the page is compared byte for byte with its headers.
- **The register.**
  - Append-only: numstat `68 0`. MB-1's register (221,639 bytes) and round 7's (290,903 bytes) are byte prefixes of the tip's (`cmp` 0, 0).
  - `SHEET-DRAFTS.md`: +12 −0, with round 7's file as a byte prefix.
  - The round-8 note quotes 5063's "**Verdict: REFUSED, on one blocking finding.**" and my "**Verdict: REFUSED, on one blocking finding (B1); RULING 123: NO.**", each found verbatim in the saved reports (`grep -c -F` = 1 each).
  - It names every change, red and bite.
  - Its revert line (`<note> 8e83f662e 01e50ae6c`, then round 7's ten) matches `rev-list` (diff rc=0).

## 3. My round-6 A1 and A2 are witnessed (test_appeals, each restored)

| id | sabotage | result |
|---|---|---|
| F1 | the route files refused words unvalidated (`ReportIn.model_construct`) | **RED**: `test_the_RECEIPT_PAGE_route_s_own_REFUSALS_store_NOTHING`, `Tuples differ: (200, b"…[1032 chars]ml>") != (422, b"…[930 chars]ml>")` |
| U1 | a connection opened before the receipt is read | **RED**: `AssertionError: a connection opened for an unsigned receipt` |

- **The 25,000-character `why`.** The limit is `ReportIn.content_text` `max_length=20_000` (`app.py:246`), enforced when `_contest_from_page` builds `ReportIn`. That happens before `submit_appeal` and before any store; the witness asserts rows unchanged.
  - The request body itself is read whole by `await request.body()` with no in-app bound, as the JSON route's body is too.

## 4. Ruling 123
- **Bound files:** `git diff --name-only 82fb510fa..f96b80351` ∩ the 14 bound files = `[]`.
- **SEALED:** the delta ∩ `tools/session.py`'s `SEALED` (12 entries) = `[]`.
- **check_source:** `PASS: 14 files, required_ids 6 reviewed_base ac26388c`.
- **Journey 1:** `shasum` is `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d`, and `git diff --quiet` over journey 1 and the contract gives rc=0.

**RULING 123: NO.** My round-6 NO stands: journey 1's bound bytes did not move this round, and the instrument is unchanged.

## 5. DRAFT words, readability and person-data
- **DRAFT words** (class 3): the deflection page's four sentences and its two last lines are under "DRAFT — not seated"; the heading is the member page's own.
- **Readability:** `test_readability_floor`: `Ran 4 tests in 0.024s` / OK.
- **The person-data guard** (`pii.non_fictional_pii`, path by path, no exemption) over `82fb510fa..f96b80351`: 7 paths, **291 added lines**, findings `[]`.
- **archmap:** "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration".

## 6. Modules (`SPINE_TEST_WORKER=5064`, one per call)

| module | result |
|---|---|
| test_appeals | `Ran 41 tests in 41.218s` / OK |
| test_member_door | `Ran 6 tests in 19.298s` / OK |
| test_journey_1_member_reports | `Ran 1 test in 21.986s` / OK |
| test_deflection_channel | `Ran 12 tests in 18.468s` / OK |
| test_human_act_actor | `Ran 10 tests in 18.106s` / OK |
| test_console | `Ran 54 tests in 18.274s` / OK |
| test_api | `Ran 23 tests in 42.347s` / OK |
| test_suite_integrity | `Ran 6 tests in 39.663s` / OK |
| test_stranger (indexed copy) | `Ran 34 tests in 5.088s` / OK |
| test_governed_handoff | the 1-minute load read **7.55** at 13:16:34 (≤ 10), so it ran: `Ran 91 tests in 657.270s` / OK, exit 0 (13:16:50 → 13:27:48), with nothing else of mine running beside it |

## BLOCKING
**None.**

## Advisory
- **A1. D5 passes green: nothing witnesses the claim that the 409 path seals nothing.**
  - Under D5 (on the callback's 409, a seal is inserted anyway), an emergency contest on a closed card leaves a **false** `redirect.deflection_sealed` on a card with no live hold: `(('closed_not_campus', 'none'), 1, 1)`. test_appeals still passes (`Ran 41 … OK`).
  - At the tip it is 0 seals.
  - A closed-card case in `test_an_EMERGENCY_from_her_receipt_PAGE…` would close the gap.
- **A2. On this route the seal records that the server sent the deflection page, not that a browser showed it.**
  - The member page's callback fires after its render; here the server seals while answering, so a dropped response would leave a seal for a page nobody saw.
  - The existing callback is weaker still (unauthenticated, keyed by a report id the open queue serves), so this is no weakening. It is a design note for the hand.
- **A3. A queued emergency contest's card engages at the drain with no seal and no sweep.**
  - Measured parity with the JSON door's queued contest and a queued emergency report: all three end engaged, unsealed and not taken.
  - This is ruling 246's lane, which J6's unlanded pass 1c would close.

## Could not verify
- **Other oracles:** CI's Python 3.12 (everything here ran on 3.14.3), the full oracle, a real `tools/stranger.py` replay, and a real browser. No web file moved this round, so I did not run vitest.
- **J6's pass 1c:** whether it would take the drained, unsealed cards (A3). It is unlanded and was not driven.
- **Door 5063:** I have not seen its report over this delta.

SAFE
