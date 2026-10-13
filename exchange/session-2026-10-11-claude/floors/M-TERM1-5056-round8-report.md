*Saved verbatim by the orchestrating hand from maker 5056's round-8 SubagentHandback message (TERM-1, round 8 on `claude/term1-correction-hold-5056`, `0909a80e2..f9948b286`, the fourth reason word under ruling 273; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:11 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5056 — TERM-1 round 8, report (as text; the harness refuses report files)

Built on `0909a80e275d39651d3156520e8eab3e811958f5`, measured at 12:28:36 IST: porcelain 0, my containers 0. Branch `claude/term1-correction-hold-5056`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/term1-correction-hold-5056`. The tip is `f9948b2866a676647d6e1a78c77a634657c24de1`, committed locally and NOT pushed (per the brief). Closed at 13:10:26 IST: porcelain 0, containers 0, stray `.pyc` 0. The branch still sits on `a2eed0dfb`; I touched nothing on `main`.

**Things you need to know first:**
1. **I found a slip of my own from round 7.** Its `(h.people ?? 0) > 0` put a `??` on a console surface, and `test_console_lexicon`'s one-home law refuses that. The module was red from `a34952838` until `87013e254`.
   - Round 7's report called its runs green, and they were, but `test_console_lexicon` was not in round 7's run list and I did not run it.
   - Red: "FAIL: test_no_surface_composes_prose_where_the_map_answers_null … Holds.tsx:855 falls back to something OTHER than the wire's own word".
   - Cured with `(h.people || 0) > 0`.
2. **Door 5060's A1 is a checker change in the AC15-1 family.** It loosens AC-15's `no lost obligation` invariant in exactly one shape: a terminal seal over a harm correction that a seat's re-issue answers is now allowed when the re-issue covers the original's people and the re-issue's own confession has ended. AC-15's own three runs never seat a re-issue, so they cannot see this change; TERM-1's witnesses do. It is registered under entry 32, with before/after.
3. **Ruling 123:** none of the 14 bound files moved (`check_source PASS 14 files bound`). Journey 3's docstring still lists the revoked-declaration shape under `no_last_inch`. I left it: the leg it describes is still not walked, and fixing one prose clause would mean an instrument re-bind. The re-bind is yours to order.
4. **The DRAFT sentence's apostrophe** is set as `’`, the convention in `lexicon.ts`. The ruling's text uses a straight `'`.

**Commits** (oldest first):
- `fccb90041` test: the fourth reason word is witnessed before it is minted. RED.
- `87013e254` fix: the round-7 `??` slip.
- `0fb4f6b64` feat: migration 0129 (provisional number).
- `c3d1c6314` test (web): the seat-opened reason renders its DRAFT sentence under the mark. RED.
- `9756a0878` feat: lexicon entry, `BUILD_AUTHORED`, the Escalations mark, and the A20 counts.
- `117f692f5` test: the act seals `opened_on_request`, with the derived reason recorded beside it. RED.
- `5463c3dbc` fix: the act seals `opened_on_request` for every person it tasks.
- `10ed43a9d` test: AC-15's leg moved verbatim into a function; the re-issue witness asks it. RED.
- `eed11ee56` fix: AC-15's leg follows the re-issue (checker change).
- `722930c1c` test: the `test_reason_visible` invisible-name witness (5060 A2).
- `093a87933` docs: the words brought true, 5060's A3 corrections, the map regenerated.
- `28a6003b9` docs: the re-issue race named in `_answers` (5060 A6).
- `035e939d1` records: SHEET-DRAFTS appended under a dated heading.
- `f9948b286` records: entry 32's round-8 note.

**Files changed, `0909a80e2..HEAD`** (+/−; sha256/16; lines):
- `ARCHITECTURE_MAP.md` +3 −2 · `021d6057af635d4c` · 1627
- `db/apply_harness.py` +29 −0 · `b98a6047b36e3301` · 2627
- `db/migrations/0129_the_last_inch_opened_on_request.sql` +76 −0 · `1f6763c730a1c110` · 76
- `design/console/DESIGN.md` +1 −1 · `928a8df685b711bc` · 1111
- `exchange/CHECKER_CHANGES.md` +96 −0 · `4cd7a37a252e7bab` · 1077
- `exchange/SHEET-DRAFTS.md` +10 −0 · `4585ad07d6a3fd46` · 33
- `packages/spine/notify/correction.py` +40 −17 · `e53175d73addbd71` · 880
- `packages/spine/notify/restore_reach.py` +14 −7 · `692ff87fdcc83add` · 1050
- `packages/spine/tests/test_ac15_worst_night.py` +59 −15 · `c4791d902c403743` · 1562
- `packages/spine/tests/test_migrations.py` +18 −0 · `00cb6c1b4bec7e0e` · 1986
- `packages/spine/tests/test_reason_visible.py` +12 −0 · `2aa8e6b6b7c6d6f2` · 1588
- `packages/spine/tests/test_terminal_correction_hold.py` +107 −40 · `6ce19136ffdaf5e9` · 1190
- `packages/spine/worker.py` +17 −0 · `283cbc9285590760` · 2601
- `web/src/console/Escalations.test.tsx` +32 −0 · `f8a226951ba94c9f` · 517
- `web/src/console/Escalations.tsx` +7 −1 · `cd00a1eaf2853e0b` · 499
- `web/src/console/Holds.tsx` +8 −2 · `10f0cc7de86597a1` · 888
- `web/src/console/lexicon.ts` +23 −0 · `aa295f28fb1afeaf` · 461

**What was done, by item:**
1. **Migration 0129.**
   - The constraint lives on `restore_reach_tasks` only; the `restore_reach.opened` seal has no CHECK of its own (I read 0094 and 0095).
   - It repeats 0094's DROP/re-ADD of `restore_reach_tasks_reason_check`: the three existing arms byte-identical, `opened_on_request` appended, the constraint name kept, the column comment brought true.
   - The header says the number is provisional: the landing re-keys the file and both `test_migrations` entries, re-counts the anchors, and keeps the corpus contiguous.
   - `ALLOWED_WEAKENINGS["0129"]` carries an authorization block citing ruling 273 and the live probe. `KNOWN_WIDENINGS` gains the 0129 widening.
   - The apply harness gains a probe: the fourth word lands on a real row, and an unruled fifth word, `opened_on_a_whim`, is refused with `named="restore_reach_tasks_reason_check"`.
   - No trigger moved, so the schema-immutability census did not move.
   - `DESIGN.md` §11-A20's derived counts moved: 118 → 119 words, reason 3 → 4, 123 → 124 in all. I replaced them in place, as the last three mintings did.
   - `lexicon.ts`: `'reason:opened_on_request'` now carries the DRAFT sentence. `BUILD_AUTHORED` comes back with exactly that one key, and the header gets a dated re-count (119 keys · 27 with a sentence · 92 null).
2. **The act seals the new word.**
   - `open_task_on_request` always writes `opened_on_request` on the task row and on the seal. Its `reason` parameter became `derived_reason`, which rides the seal: whatever `derive_unreached` finds true, or None.
   - ponytail: the same None covers both "no reason is true" and "the derivation refused".
   - `high_need` is computed as in round 6. The sweep's own tasks are unchanged.
   - The Escalations read returns the word, and `Escalations.tsx` shows the DRAFT sentence with "DRAFT, not locked" once on that row.
3. **Door 5060's advisories:**
   - **A1:** reconciled, as above. The invariant also no longer raises on a harmed list that is not a list.
   - **A2:** the witness body now names a notice and asserts the member-ref sentence. An empty ref is refused first by `string_too_short`, and the test asserts that too.
   - **A3:** dated lines in `worker.py`: (a) the "HAS an exit" overclaim for a legacy notice-less harm correction on a card that never drafted a notice; (b) the stale "(optional in CorrectionIn)".
   - **A4:** no gate added. `people > 0` already covers the untied `reach_unreadable` (0 people), and round 7's web case pins it. Gating on `correction_event_id` would hide a lawful act: an untied confession's `never_sent` or `no_last_inch` people are counted, and the act does not need the correction id.
   - **A5:** stated in the note and in the new SHEET-DRAFTS section: the two copies are merged by hand at landing.
   - **A6:** the race is now named in `_answers` and in the act's docstring, with its guards and the upgrade path.
4. **Round-8 note and SHEET-DRAFTS:** the note sits under entry 32 and cites ruling 273, quotes 5060's verdict with its saved path (`exchange/session-2026-10-11-claude/DOOR-TERM1-a-r6-5060.md`, sha256/16 `c8cca0c007986fbe`, REFUSED), and lists every red and every changed assertion. SHEET-DRAFTS gains "TERM-1's fourth reason word, ruling 273 — drafted 12:57 IST, 2026-10-13".

**Changed assertions, before → after:**
- **`test_ac15_worst_night`** (new in the branch), the `no lost obligation` terminal leg:
  - Before: `jsonb_array_length(harmed) > 0 AND NOT EXISTS(<its confession ended before seq>)`
  - After: `CASE WHEN jsonb_typeof(harmed)='array' THEN jsonb_array_length(harmed) > 0 ELSE true END AND NOT EXISTS(<its confession>) AND NOT EXISTS(<a human-actored correction.issued before seq that answers it, names someone and its notice, covers its readable list, and whose own confession ended before seq>)`
- **`test_terminal_correction_hold`** (new in the branch):
  - `…REFUSES_every_person_no_RULED_reason…` was renamed `test_a_SEAT_opens_the_LAST_INCH_for_each_word_sealed_OPENED_ON_REQUEST_and_the_card_CLOSES`.
    - Before: 409 equal to UNRULED, no task, no seal, the hold stands, cards "active".
    - After: 200, opened 1, task reason `opened_on_request`; the seal's `{reason, derived_reason, hold, requested_by} = {opened_on_request, None, word, seat}`; the Escalations reason `opened_on_request`; the task is walked; cards "resolved".
  - `…opens_under_the_RULED_reason_TRUE…` was renamed `test_the_LAST_INCH_act_records_the_DERIVED_reason_beside_OPENED_ON_REQUEST`.
    - Before: `[("endpoint_suppressed",)]`.
    - After: `[("opened_on_request",)]`, and the seal's `derived_reason == "endpoint_suppressed"`.
  - The re-issue witness and the machine-row witness gain the AC-15 agreement asserts.
- **`test_reason_visible`** (pre-existing on main):
  - Before: body without `corrects_notice_id`; 422.
  - After: body with a notice; 422, plus the refusing rule's own words.

**Reds, verbatim** (worker 5056):
- **Migration:** "FAIL: test_a_vocabulary_WIDENING_DECLARES_THE_WORDS_IT_ADDED … Items in the second set but not the first". The apply harness exited 1 with "ERROR: new row for relation "restore_reach_tasks" violates check constraint "restore_reach_tasks_reason_check"".
- **Lexicon** (red by the schema itself at `0fb4f6b64`): "Lists differ: [] != ['reason:opened_on_request']" and "Missing anchor: 'TOTAL over 119 words'".
- **Face:** "AssertionError: expected 'opened_on_request' to be 'A named seat opened this person’s las…'" (Tests 1 failed | 28 passed (29)).
- **Act:** "AssertionError: 409 != 200 : {"detail":"no ruled reason word is true for this person; the reason vocabulary waits on the founder"}" for each word; "Lists differ: [('endpoint_suppressed',)] != [('opened_on_request',)]" (failures=5).
- **AC15-1:** "psycopg.errors.InvalidParameterValue: cannot get array length of a scalar" and "Lists differ: ['91ea9834-…'] != []" (failures=1, errors=1).

**Reds by sabotage** (each applied, run and restored):
- Mark always shown: "× … a ratified reason carries no mark".
- `BUILD_AUTHORED` naming another key: "FAIL: test_every_sentence_cites_a_drawing_line_or_declares_itself_mine".
- `derived_reason=None`: "AssertionError: None != 'endpoint_suppressed'".
- AC-15's clauses removed one at a time, each turning one shape red:
  - actor → machine_otherwise_lawful
  - non-empty → human_naming_nobody
  - notice → human_naming_no_notice
  - coverage → human_naming_other_people
  - the whole re-issue clause → the re-issue witness, two shapes
  - the re-issue's own-confession clause → failures=3
- Door 5060's own member-ref sabotage: "AssertionError: 404 != 422 : …" (FAILED (failures=6)).

**Greens.** Unless marked, these ran at `035e939d1`; the only commit after it, `f9948b286`, touches `exchange/CHECKER_CHANGES.md` alone. One per shell call, `SPINE_TEST_WORKER=5056`.

| Module | Exit | Result |
|---|---|---|
| test_terminal_correction_hold | 0 | Ran 15 tests in 60.080s, OK |
| test_restore_reach | 0 | Ran 16 tests in 16.917s, OK |
| test_correction | 0 | Ran 7 tests in 16.571s, OK |
| test_confession | 0 | Ran 53 tests in 22.769s, OK |
| test_terminal_organ | 0 | Ran 28 tests in 24.226s, OK |
| test_console | 0 | Ran 54 tests in 17.403s, OK |
| test_console_lexicon | 0 | Ran 17 tests in 0.435s, OK |
| test_console_route_guard | 0 | Ran 9 tests in 0.028s, OK |
| test_human_act_actor | 0 | Ran 10 tests in 17.819s, OK |
| test_ac15_worst_night | 0 | Ran 3 tests in 64.705s, OK |
| test_reason_visible | 0 | Ran 22 tests in 37.058s, OK |
| test_migrations | 0 | Ran 10 tests in 0.427s, OK |
| test_migration_release | 0 | Ran 18 tests in 39.276s, OK |
| test_schema_immutability | 0 | Ran 5 tests in 18.371s, OK |
| test_journey_1_member_reports | 0 | Ran 1 test in 21.316s, OK |
| test_journey_3_recipient_guided | 0 | Ran 1 test in 28.731s, OK |
| test_suite_integrity (at `f9948b286`) | 0 | Ran 6 tests in 40.352s, OK |
| test_fictional_register (at `f9948b286`) | 0 | Ran 13 tests in 12.540s, OK |
| test_tenancy_guard (at `f9948b286`) | 0 | Ran 11 tests in 19.084s, OK |

- **Apply harness:** re-pointed to container `spine-scratch-pg-5056` via `import apply_harness as h; h.CONTAINER='spine-scratch-pg-5056'; h.main()`. Exit 0: "db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL", including "• the fourth reason word (0129, ruling 273 2026-10-13) …". The container was removed.
- `npm --prefix web test`: exit 0, "Test Files  11 passed (11)" and "Tests  390 passed (390)".
- `tsc --noEmit -p web`: exit 0, 0 lines.
- `tools/archmap.py --check` (at `f9948b286`): exit 0, "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration".
- Person-data guard over `0909a80e2..HEAD`: "added lines scanned: 552 | lines with kinds: 0 | kinds: []" and "whole-text kinds: []".
- Ruling 123: "check_source PASS 14 files bound".

**DRAFT sentence, verbatim:** "A named seat opened this person’s last inch and gave the reason." (11/11 words). It renders under "DRAFT, not locked" on the Escalations row and waits for his weekly lock. Two round-7 row sentences are gone because the act no longer gives them: "no ruled reason word is true for this person; the reason vocabulary waits on the founder" and "the delivery record carries a shape the reach derivation refuses: nothing was opened".

**Not done, and why:**
- The journey 3 re-bind (see item 3 above).
- Door 5084's A2 and A4, and door 5061's A2, A3 and A5: not in this brief.
- Nothing pushed, fetched or landed.

**Doors owed:** 5061 and 5084 under §4.8b, then 5060.

**Revert, newest first** (entry 32's text and the SHEET-DRAFTS sections stay, append-only): `git revert --no-edit 28a6003b9 093a87933 722930c1c eed11ee56 10ed43a9d 5463c3dbc 117f692f5 9756a0878 c3d1c6314 0fb4f6b64 87013e254 fccb90041`

Every commit carries `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN`.
