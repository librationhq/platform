*Saved verbatim by the orchestrating hand from worker 5072's round-2 SubagentHandback message (M-EM1-RECUT round 2, the mechanical round on claude/em1-recut-5072, 50385f18f..a947eb415; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:49 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5072, round 2: the doors' advisories on `claude/em1-recut-5072` — report

All ten items are done in nine commits on my branch only. No push, no fetch, no `gh`, no other worktree touched, no agents spawned. Every run used worker 5072. Clock (`date`, IST): started Mon Oct 12 06:19:25 2026, closed Mon Oct 12 06:48:02 2026.

**State at start:** W HEAD `50385f18f6930cf3aa675e4ef4fc2fb2d9a2522a` (as expected), porcelain 0, no containers named 5072. I read all three door reports in full (5077, 5078, 5079) before editing.

**State at close:** W HEAD `a947eb41512b0e1892e9c627da6f20132fcda539`, porcelain 0, no containers or volumes named 5072.

## Items, one commit each (oldest first), each with its red and its green

1. **`e125285c3` web: W-1 asks for the operator's own attempt; W-7 split at its semicolon.**
   - W-1's third sentence now reads, verbatim from door 5078: "If you try to reach them by your campus's own means, record here what you tried and what happened. Then the handoff can be confirmed."
   - The first two sentences are unchanged. W-7 is split at its semicolon with no word changed. The old words are kept struck in dated comments. J6's `WEB_REACH` is not touched.
   - **Departure:** the pieces are 19 and 6 words for W-1, and 13 and 11 words for W-7. All are within 20 words, but not all are 12–19 as the brief asked. I used the door's exact text for W-1 and changed no word of W-7.
   - The vitest file held neither text, so I added two H-1 assertions, each pinning the row's whole text.
   - Red (test alone): `AssertionError: expected [ Array(1) ] to include 'This person reported by text. This pa…'` at `Holds.test.tsx:558:37`, `Tests 1 failed | 32 skipped (33)`.
   - Red (W-1 changed, W-7 not): `…to include 'your record of what was tried — never…'` at `:564:37`.
   - Green: `Tests 33 passed (33)`.
2. **`cd233dfbb` test: H-2 gains `expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)` and W-2's presence.**
   - Red (mark gated `{smsOnly && !releasable && (`, uncommitted): H-2 `×` with `AssertionError: expected [] to have a length of 1 but got +0` at `:590:49`. H-1 stayed `✓`. `Tests 1 failed | 32 passed (33)`.
   - Restored with `git checkout --` (`diff --quiet HEAD` exit 0). Green: `33 passed`.
3. **`2abc977d1` docs: one sentence added to the route's ceiling paragraph.** The guard knows `email` and `phone` only, so a NAME typed into the reason passes and is sealed into the chain and the export. No guard was added (ruling 236). This is words only, with no witness.
   - **My error:** this commit's work manifest says `4 1`, but `git show --numstat` gives `5 1`. I typed the figure. It is corrected in the next commit's body, and the commit was not rewritten.
4. **`4af6affa8` web: `Holds.tsx`'s header now matches the file.** "in its own comment" is struck and replaced by "in a comment that names it", with a dated line saying three comments mark the eight sentences (`:390`, `:442`, `:458`). Words only.
5. **`4c9edc7c9` test: leg 12 runs the text alone first.** One beat runs on the ratified campus with the fake in the seam, then `assertEqual(gh.cutc_store(path, other), ([], {}))` and a FIXTURE check that the episode is `manual_required`. Only then is the web control added and the beat run again. The control's three assertions are unchanged.
   - Red (pass 1b records an accepted call for each texted card, scratch edit): `line 474` / `AssertionError: Tuples differ: ([], {'accepted': 1}) != ([], {})`, `Ran 1 test in 19.725s` / `FAILED (failures=1)`.
   - **The ceiling, measured:** I made the text send only when no card on the campus is at `contact_attempted`. The new leg reds at `:474` the same way. The pre-round-2 leg (4af6affa8's file laid in place, then restored, `cmp` 0) stays GREEN: `Ran 1 test in 22.182s` / `OK`.
   - Green: `Ran 1 test in 24.357s` / `OK`.
   - Item 5(b), the append to 32c, is in commit 9.
6. **`00164e167` test: `refuses("I4b-live", "".join(("+1","212","555","4242")))` after I4, while the hold is live.** It checks 422, that the number is absent from the response, and that the staged count is unchanged. The after-I7 I4b is kept, and the docstring gains a dated line.
   - Red (E.164 branch replaced by `rb""` in `pii.py`): `line 930 … line 919, in refuses` / `AssertionError: 200 != 422 : I4b-live`, `Ran 1 test in 23.382s` / `FAILED (failures=1)`. Under that sabotage the probe was staged into the test database, which the cleanup destroyed with the container.
   - Green: `Ran 1 test in 26.411s` / `OK`.
7. **`12aa1bebd` test: W-L1, the card-lock witness.**
   - A cursor wrapper inside the test pauses connection A after the act's `SELECT overlay FROM spine.cards`; the product path is unchanged. Connection B runs `confirm_handoff`, and the test polls B's `wait_event_type` in `pg_stat_activity` under a 30 s bound.
   - It asserts that B blocks on `Lock` and never finishes first, that both acts then succeed, that the staging order by `staging_seq` is attempt, attempt, confirmation, and that the card ends `handoff_confirmed`.
   - It is deterministic: events plus a bounded poll, with no sleep a result depends on. I wrote it fresh and did not read 5079's `contend.py`.
   - Red (`FOR UPDATE` dropped): `line 1065` / `AssertionError: False is not true : the confirmation committed while the attempt held its read of the hold`, `Ran 1 test in 23.670s` / `FAILED (failures=1)`.
   - Green twice: `23.451s` and `25.929s`, both `OK`.
8. **`a435fa7a9` test: W-B1 calls `record_contact_attempt` directly.**
   - A blank `actor_ref` raises `ValueError` mentioning "nobody's attempt". An invisible reason raises `ValueError(ATTEMPT_WITHOUT_REASON)`. The card stays `engaged` with nothing staged.
   - Red (name belt removed): `AssertionError: ValueError not raised`, `48.912s`, `FAILED`. Red (reason belt removed): the same, `29.346s`, `FAILED`. Green: `27.719s` / `OK`.
   - Items 7 and 8 were measured on a working file that held both methods. The committed bytes are equal, but the W-B1 lines sit one line lower in the commit, which its message states.
9. **`a947eb415` register: a dated round-2 note appended (+56 −0).** It records:
   - the three doors by path and quoted line;
   - 32b: condition 2 answered by 5077, and condition 4 re-run by it;
   - the 32c append (5079's reverse-direction measurement, quoted with its path), plus 5077's ceiling and its cure;
   - every added assertion verbatim (none changed or removed);
   - counts by 32c's definition: test methods 14 → 16, helpers 13 → 13, assertion calls 137 → 151; `Holds.test.tsx` `it` 27 → 27, `expect(` 80 → 84;
   - the partition (below), and the advisories not taken.
   - **Partition (item 9):** `discover`, `partition(mods, 6)` and `check_complete` at the head give 154 modules, widths `[26, 26, 26, 26, 25, 25]`, and `[]`. Main's exported tests give the same, and the shard lists are equal (`diff` exit 0). EM-1 adds 0 test modules.

## Modules at the final head, one per call (each exited 0)
- test_overlay_release: `Ran 16 tests in 77.513s` / `OK`
- test_human_act_actor: `Ran 10 tests in 25.088s` / `OK`
- test_journey_1_member_reports: `Ran 1 test in 23.143s` / `OK`
- test_console_route_guard: `Ran 9 tests in 0.030s` / `OK`
- test_console: `Ran 54 tests in 25.012s` / `OK`
- test_pii: `Ran 18 tests in 21.362s` / `OK`
- test_suite_integrity: `Ran 6 tests in 40.934s` / `OK`
- test_fictional_register: `Ran 13 tests in 12.716s` / `OK`
- `npm --prefix web test`: `Test Files 11 passed (11)`, `Tests 373 passed (373)`
- `archmap --check`: byte-equal, exit 0; nothing to regenerate.
- Person-data guard over all 285 round-2 added lines: `[]`.

## Files, round 2 (`50385f18f..HEAD`: 5 files, +285 −10)

| + | − | sha256 (16 hex) | file |
|---|---|---|---|
| 56 | 0 | a2b9be5d125ad2ab | exchange/CHECKER_CHANGES.md |
| 5 | 1 | eb3724346062f0d1 | packages/spine/api/console_api.py |
| 182 | 1 | e468dcd4ec84de10 | packages/spine/tests/test_overlay_release.py |
| 22 | 1 | ac9f75e60420c223 | web/src/console/Holds.test.tsx |
| 20 | 7 | 33ee7dba9cbe3a80 | web/src/console/Holds.tsx |

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/em1-recut-5072 revert a947eb415 a435fa7a9 12aa1bebd 00164e167 4c9edc7c9 4af6affa8 2abc977d1 cd233dfbb e125285c3`

## What the hand must carry in the landing message (item 10, not mine)
- **5077's A1 departure:** "The re-cut lands EM-1 on a main without EM-2, which departs from door 4801's A1." Its consequence: "EM-2, the appeals unit and any later change to journey 1 must re-cut over `c3284e34…` and re-bind under ruling 123 with their own doors."
- **5079's A1:** PII-1 is met. EM-2 is not on main, which is an ordering call. The partition is now re-derived (above). The maker's commits carry no `Landing-Basis` trailer, so the landing must supply it: none of my nine round-2 commits carries one either.

## What I did not do, and departures
- **Your brief inverts 5077's ceiling.** You wrote "only when another eligible card shares its beat". The door's words, at `DOOR-EM1-b-5077.md:167`, are "only when **no** other eligible card shares its beat". I quoted the door, and that is the defect I measured.
- **32b condition 1 is still unsigned in words.** No door on this base writes that it signs journey 1's bytes. 5079 records the digest and runs journey 1 green, but does not sign them. I named this for the hand in the note.
- **Advisories left standing:** 5078's A4 (TERM-1's door), A7 (screenshots, the hand's) and A8; and door 4801's A3, A6 and A7. Round 2 did not take them.
- **What the sabotages were:** the leg-12 sends were scratch edits that write a call row into the fake's store. A real send through `accept` needs a prepared attempt and a permit, which the guard never grants a texted card.
- **Container churn:** each red and green run started and removed container `spine-intake-test-pg-5072`, and none remains.
- **Scratch:** only under `<scratchpad>/5072/` (logs, the sabotage scripts, `main-tests/`, file copies).

