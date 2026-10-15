*Saved verbatim by the orchestrating hand from worker 4976's round-5a SubagentHandback message (M-APPEALS round 5a on claude/appeals-4976, 127cf5edf..f18b868ee; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:52 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 5a on `claude/appeals-4976`. All six items are committed and every module, check and test the brief named passes at the tip. Item 7 (round 5b) is read but not built, as the brief asked. Local only: nothing pushed or fetched, no `gh`, no PR.

**State at start** (`date`: Mon Oct 12 06:31:35 IST 2026 — my clock, not past 06:40 as the brief said)
- W's HEAD was `127cf5edfa2507702eb727ee0ca843d04b5ed1bd`, as expected.
- `status --porcelain --ignored` printed 0 lines; 0 containers named 4976.
- I read both door reports whole before editing.

**State at close** (06:50:34 IST)
- HEAD is `f18b868ee4e967118ba8455dd352a064e2c164a5`; porcelain 0; 0 containers.
- My temporary `web/node_modules` symlink (to the main checkout's copy; the lockfiles are byte-equal) was removed after vitest.
- The scratch exports are deleted. Everything else sits under `scratchpad/4976/r5/`.

**Items** (all reds and greens in scratch copies; W was never sabotaged)

1. **5063 A2, B1's regression attribution → `5d3c89f8b`.** I re-measured with one drive per commit, in exports of `packages` and `db`: 30 identical alarms from one receipt through `POST /api/reports`, real cap, fresh database. Delta is (cards, appeals, staging, overflow).

   | commit | replies | distinct appeal ids | delta |
   |---|---|---|---|
   | `a4e61bb6f` | `{(200, 'appealed', True): 30}` | 1 | `(0, 1, 1, 0)` |
   | `fcc922db1` | the same | 30 | `(0, 30, 30, 0)` |

   - So the regression is `fcc922db1`'s. Door 5063 was right; door 5064's attribution, which I had followed, was wrong.
   - `fcc922db1` let a content match collapse only into the same identity's appeal, and a hit steps the identity aside. `3c0e5dcb1` carried that forward.
   - Corrected append-only in three places, no line removed: a dated sentence after `appeal.py`'s throttle comment, a comment in the witness, and a register correction pointing back at the first round-3 correction.

2. **5063 A4 / 5064 A3, provenance on the direct path → `ce59cbac0`.** New test `test_a_DIRECT_appeal_SEALS_where_it_was_RECEIVED`.
   - It checks that a calm anchored contest and an un-anchored appeal each seal `provenance` with source `member_web`, chain `direct`, and a parseable time no later than now.
   - Red with `provenance=provenance` dropped from the calm call: `AssertionError: Tuples differ: (None, None) != ('member_web', 'direct')`.
   - Red with it dropped from the gated call (un-anchored, or an admitted anchored alarm): the same line.
   - Green: `Ran 1 test` / `OK`.

3. **5064 A1, the S3b witness → `0e46f7632`.** New test `test_a_receipt_s_REPEATED_alarm_never_lands_on_ANOTHER_s_appeal`: Ana contests report A with an alarm; Dana contests report B with the same words twice.
   - It asserts Dana's second alarm has Dana's first appeal id and Dana's card id.
   - Red under S3b (anchor predicate dropped, per-report namespace kept): `AssertionError: Tuples differ` — both ids differ from Dana's. That they are Ana's is door 5064's drive; my output does not show it.
   - Green: `OK`.

4. **5064 A4, the stale docstring → `c2f5cff5b`.** `_open_queued_appeal` now says it opens un-anchored appeals and anchored alarms (by their token's hash). The old word is struck but kept, which is the 2 deletions. Words only.

5. **5063 A1 / 5064 A2 and A5, sentences → `1bf83259b`.**
   - **The render seal:** true for an admitted contest only. A contest queued in a flood is engaged at the drain and no sweep takes it, the same as a queued emergency report (ruling 246's lane). So this is parity, not a regression.
   - **J6:** by my own read-only reading of `claude/j6-held-card-4956` at `ba6d5cdf7` (`_UNRENDERED_ENGAGED`), pass 1c would take that card. Not driven.
   - **The flood bound is a rate, not a total.**
   - Both sentences are in the register. They are also appended beside the code words that said otherwise: `ReportPage.tsx`'s contest comment and `appeal.py`'s throttle ceiling.
   - The page's `queued={false}` for a contest is named as a `ponytail:` ceiling. No behaviour changed.

6. **The round-5a note → `f18b868ee`.** It is under entry 33 and quotes both verdicts with their paths:
   - 5063: "**Verdict: SAFE. No blocking finding.**"
   - 5064: "**Verdict: SAFE.** … I found nothing in round 4 that weakens or bypasses an existing check."
   - It also carries every red and the added assertions verbatim. No pre-existing assertion was removed, loosened or renamed. Re-binding is not owed: `git diff --stat 127cf5edf HEAD` over the 14 bound files and `tools/stranger_sources.json` printed nothing.

**Runs at `f18b868ee`**, once each, one per call. All exit 0 / OK:

| module | result |
|---|---|
| test_appeals | `Ran 30 tests in 45.948s` |
| test_damper | `Ran 58 tests in 26.940s` |
| test_journey_1_member_reports | `Ran 1 test in 27.852s` |
| test_overlay_release | `Ran 11 tests in 37.564s` |
| test_suite_integrity | `Ran 6 tests in 38.641s` |
| test_fictional_register | `Ran 13 tests in 12.396s` |

- `npm --prefix web test -- src/ReportPage.test.tsx`: `Test Files 1 passed (1)`, `Tests 2 passed (2)`.
- archmap: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data guard (`non_fictional_pii`, path by path, no exemption):
  - `127cf5edf..HEAD`: 5 paths, 133 added lines, `line hits 0 [], joined []`.
  - `a2eed0dfb..HEAD`: 25 paths, 2653 added lines, `line hits 0 [], joined []`.

**Files** (round 5a: 5 files, +133 −2; unit since main: 25 files, +2653 −92)

| file | lines | sha256 (16 hex) | +/− this round |
|---|---|---|---|
| exchange/CHECKER_CHANGES.md | 960 | fe0fbe7845f30c38 | +57 −0 |
| packages/spine/appeal.py | 553 | adedefabc33e345c | +14 −0 |
| packages/spine/intake/damper.py | 1461 | 58b2406b7af4069f | +5 −2 |
| packages/spine/tests/test_appeals.py | 1021 | 16c81d19ca3bb9e4 | +48 −0 |
| web/src/ReportPage.tsx | 327 | 46bdf37448ff1aac | +9 −0 |

**Not done, and why**
- **Item 7 / round 5b:** not built, as the brief says. Moving the contest onto `GET /r/{receipt}` waits for MB-1's two doors.
- **Door 5063's A3:** varied alarms from one receipt still become one row each once drained. It is recorded, not changed: changing it collides with B4's "never held behind a quieter appeal" and batch item 39.
- **The page's `queued={false}` for a queued contest:** named as a ceiling, not fixed, because the brief said sentences, not code. The fix is about two lines: keep `disposition` in `Contest` and pass it as `queued`.
- **Commit trailers:** the six round-5a commits carry the harness's current trailer pair, `Co-Authored-By` then `Claude-Session: https://claude.ai/code/session_0156dvruAeechNVNWiviCYqm`. Earlier rounds carry `Claude-Session: libration-phase-1-784211`. I followed the harness's latest attribution instruction over "rules as before". `check_landing.py` reads the session trailer by shape, so both pass.
- **Not run:** CI's Python 3.12, the full oracle, test_governed_handoff, and any module the brief did not list.

**What round 5b will need from me** (from MB-1 report §11, read-only)
- **Re-homing onto `GET /r/{receipt}`:** move `contested` and `answered` (and the DRAFT mark) out of my extended `ReportReadOut` and `report_read`, which MB-1 deletes, into `receipt_door.status`/`render`.
- **A decision from you first:**
  - Does `receipt_token` (0129, hash-stored, the appeal's proof) or MB-1's `receipt` prove an anchored contest? One report should not carry two capabilities.
  - If MB-1's wins, I would drop 0129's column and its token minting, and re-point `_proved` and the page's `contestIt` at the receipt.
  - That is your decision with ruling 252 and door 5050's A7 (gating the read on the token).
- **The un-anchored appeal's read "by the appeal id"** has no capability under MB-1. It needs its own receipt or its own door; the queued-row-receipt ceiling meets it there.
- **Journey 1:** rewrite ⑦'s legs on the receipt route, then re-bind journey 1 in `tools/stranger_sources.json` (ruling 123's second door owed then).
- **Migration number:** renumber 0129 against MB-1's and EM-1's numbers at landing.
- **Both doors again:** an ordinary door and a 64(b) door.

**Doors owed on this tip:** a fresh ordinary door and a fresh ruling-64(b) door. No ruling-123 door, since no bound file moved.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-4976 revert --no-edit f18b868ee 1bf83259b c2f5cff5b 0e46f7632 ce59cbac0 5d3c89f8b`
then:
- round 4: `127cf5edf d5b947882 2bbbf6787 1a981d89d e04f3c546 bd31d3190 d04e181d1 94e80454c 642912203`
- round 3: `d099d4a21 9c0cf699f ec034bf99 90e82925e 3c0e5dcb1 de8adeb00 e1a5db29d fcc922db1 a4e61bb6f 35803ca96 5fb080e8f 57b80fc3d 59a97554a 8f3a90bf8`
- round 2: `8a8d15817 f28cbea00 091192cd9 45379e52d c87351785 856e29043`
- round 1: `758fafd42 d79169e68`

No revert has been run.

f18b868ee4e967118ba8455dd352a064e2c164a5
