*Saved verbatim by the orchestrating hand from worker 4976's SubagentHandback message (M-APPEALS round 2, the four blocking cures on doors 5011, 5012 and 5013; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:17 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 2 on the appeal (`claude/appeals-4976`, local only; nothing pushed, nothing fetched). The new tip is `8a8d15817fa7097dc44b6273b21ddbf5d9c959b2`. Every round-2 module passed there, each cure went red first under the door's own drive and then green, the tree is clean, and my container count is 0.

**Where the stop left it (measured 18:49:44 IST).** HEAD was `856e29043`, with B2 committed. B1 was finished but not committed: its red was captured, the cure was in place, test_appeals and journey 1 were green and the map was regenerated. Those were the 9 dirty paths. I committed them unchanged as `c87351785`, then carried on with B3. No container of mine was present at the resume.

**Commits after `758fafd42`, with numstat**

`856e29043` B2: the collapse keys on (identity, report).
- appeal.py +12 −4
- test_appeals.py +34 −5

`c87351785` B1: a per-report receipt token.
- 0129_the_receipt_holds_a_token.sql +32 −0 (new; number provisional)
- api/app.py +31 −9
- appeal.py +41 −24
- intake/damper.py +5 −2
- intake/intake.py +10 −4
- test_appeals.py +72 −19
- test_human_act_actor.py +2 −1
- test_journey_1 +18 −10
- ARCHITECTURE_MAP.md +3 −2

`45379e52d` B3: the throttle keys on content and identity.
- appeal.py +40 −16
- test_appeals.py +30 −1

`091192cd9` B4: a tripwire hit holds the appeal's card.
- api/app.py +5 −3
- appeal.py +50 −10
- test_appeals.py +44 −0

`f28cbea00` item 5: the member's sentence names no seat.
- api/app.py +5 −1
- appeal.py +11 −4
- test_appeals.py +9 −3
- test_journey_1 +8 −4

`8a8d15817` records: the re-binding and entry 33.
- exchange/CHECKER_CHANGES.md +60 −0
- tools/stranger_sources.json +1 −1

Since main: 15 files, +1449 −45.

**Red, then green.** Each red is the door's own drive, run against the commit before the cure.
- **B2** (A/B drive): red at `758fafd42` with "a contest of B was swallowed by the contest of A". Green at `856e29043`.
- **B1** (guess drive): red at `856e29043` with `200 unexpectedly found in [404, 404, 200] : a guessed identity opened an appeal on her report`. That run also had 9 KeyError errors, because the other tests had already moved to tokens. Green at `c87351785`, journey 1 green.
  - The token is minted only when the web door admits a report. It is returned once in `ReportOut.receipt_token` and stored as sha256 only. The overflow drain, the readmit path and SMS never receive one.
  - The appeal is sealed `reporter-of:<report id>` with `tier` (the report's own) and `via:"receipt_token"`.
  - No token, a wrong token and a report that does not exist give one byte-identical 404 (status, body and content-type, checked against the read's), and none writes a row.
  - A `reporter_ref` on an anchored appeal is refused 422 on the shape of the body, before any read. The door's three ref guesses therefore all answer the same 422, and nothing is written.
- **B3** (30-POST drive): red at `c87351785` with `30 != 1`. Green at `45379e52d`: deltas of 1 appeal, 1 card and 2 seals.
  - The key: inside the 24 h window (seed #19), an appeal joins the open appeal on the same anchor that shares either its identity or its `damper.content_key` over the words, where and when.
  - The false claim at appeal.py:55–57 is struck. The leg still open, varied words under varied refs, is named.
- **B4** (smoke drive): red at `45379e52d` with `'none' != 'engaged'`. Green at `091192cd9`.
  - The `tripwire{version, hit}` result is sealed. The un-anchored card is born engaged. An anchored card engages under the `overlay_engage` guard, as a compare-and-swap.
  - A hit skips the identity leg, so it is never held behind a quieter appeal from the same person.
  - Cards already confirmed by a human (`handoff_confirmed`), with a live hold, or closed are not engaged. Those ceilings are written in the code.
- **Item 5** (door 5013's A1): red at `091192cd9`, where the read showed "that: ops-lead." and the reply raised `KeyError: 'mark'`. Green at `f28cbea00`.
  - The sentence is now "You said this was wrong. A named human holds that.", and the DRAFT mark is on the reply too.

**Re-binding (ruling 123).**
- `check_source` first refused at 18:59:41 IST with `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- Journey 1 moved `1b5b2d8d…` → `7da094818e21e8c00c91fb6e74c47f5770deaa1e48e76eb2210ea1f0ceaa25f0`. Nothing else in the contract moved.
- Afterwards it printed `source contract OK`.
- The guard did not refuse the `sed` (exit 0).

**Entry 33** quotes each cure against door 5011's B-headings in the door's own words, and every changed assertion before and after, including test_appeals' cited :139–148. It records the doors' verdicts and corrects entry 32 in new text, never by edit (door 5013's A2, A3, A5; door 5011's A9). Doors owed on this tip: a fresh ordinary door, a fresh 64(b) door, and ruling 123's second door on this re-binding.

**Runs at `8a8d15817`**, once each, `SPINE_TEST_WORKER=4976`, all exit 0:

| module | tests |
|---|---|
| test_appeals | 13 |
| test_api | 23 |
| test_damper | 57 |
| test_tenancy_guard | 11 |
| test_access_matrix | 6 |
| test_journey_1 | 1 |
| test_journey_5 | 1 |
| test_verification | 47 |
| test_human_act_actor | 10 |
| test_stale_clock | 21 |
| test_paging | 12 |
| test_fictional_register | 13 |
| test_suite_integrity | 6 |
| test_migrations (beyond your list; new migration) | 10 |
| test_intake (beyond your list; intake changed) | 17 |
| test_stranger (beyond your list; the contract) | 34 |

- `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- I removed the container test_paging leaves behind; count 0.
- Person-data scan with `non_fictional_pii` over the 1,449 added lines since main: 0 line hits, and `[]` on the joined text. No token value was printed anywhere.

**Not done, and why**
- The structural leg of B3 (varied words under varied refs): an appeal has no queue that would not itself be a permanent row.
- The release of a bare engaged card: it has no report, so nothing can seal its deflection.
- The person-data choice on `concerns` (door 5011's A7) is inside ruling 236's privacy boundary and goes to the founder.
- Also owed: the console sentences (A3), the 0004/F-4 record (A4), a clock for an unheld appeal (A5), the console reader role (A8), and a paused clock's policy (A10).
- Journey 1's own contest contains "smoke", which trips the wire. Its card's hold was already confirmed by a human (`handoff_confirmed`), so the hit is sealed and the card is not re-engaged.
- **Trailer:** I kept the brief's `Claude-Session: libration-phase-1-784211` line. The harness's newer reminder asks for a session-URL line instead; I did not use it, so this branch stays consistent with your landing shape.

**Revert**, newest first: `git -C <HOME>/Work/.libration-platform-worktrees/appeals-4976 revert --no-edit 8a8d15817 f28cbea00 091192cd9 45379e52d c87351785 856e29043`. To return to main, follow it with `758fafd42 d79169e68`.

8a8d15817fa7097dc44b6273b21ddbf5d9c959b2
