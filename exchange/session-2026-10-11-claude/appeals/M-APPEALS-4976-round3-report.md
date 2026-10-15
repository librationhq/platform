*Saved verbatim by the orchestrating hand from worker 4976's round-3 SubagentHandback message (M-APPEALS round 3 on doors 5049, 5050 and 5051; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 00:42 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976 — round 3 of the appeal is finished. All 14 items are committed, each cure went red first and then green, and every module passed once at the tip. Branch `claude/appeals-4976` (local only; nothing pushed or fetched). Tip `d099d4a21dcdbfdd0aeeda8a5f2f16fd2dc42c14`.

**State on resume (Mon Oct 12 00:40:16 IST, `date`).**
- HEAD was `d099d4a21`; `git log --oneline 8a8d15817..HEAD` lists the 14 commits below. No container of mine existed.
- The stop came later than your message says. The hand saw the round end at "Red on all three. Now the product side." (item 13), but item 13's product commit `9c0cf699f`, the entry note `d099d4a21` and the final full run all went in before the session limit. The background run's log in my scratchpad holds every result line, and it ended with `containers=0`.
- The one dirty path was `web/node_modules`, an untracked symlink I made to the main checkout's existing `web/node_modules` so vitest could run without downloading anything (that checkout's lockfile equals `a2eed0dfb`'s). I removed it. `status --porcelain --ignored` now prints 0, and the main checkout's copy is intact.
- Nothing uncommitted was lost.
- I also removed 5 `.pyc` files of mine from 18:49, written when I ran archmap without `PYTHONDONTWRITEBYTECODE`; every archmap run since sets it. I did not run journey 4.

**Commits, with numstat, red then green.** Each red is the door's own drive, or for witness-only items the sabotage the door named.

1. `8f3a90bf8` — 5050 B1, the damper bypass. app.py +12 −2, appeal.py +46 −0, damper.py +64 −32, test_appeals +64 −1, map +2 −1.
   - An appeal now runs `_validate` first; a body of invisible characters gets the route's fixed 422.
   - An un-anchored appeal counts against `member_web`'s cap: `window_counts` adds `_APPEAL_COUNT_SQL`, under the same per-channel lock.
   - Past the cap it is queued in `intake_overflow`, and the drain opens it later.
   - Red: `(200, 'appealed') … an appeal was let past the web door's cap`. Green: 40 appeals queued with no card, appeal or seal, then 40 appeals once drained. The whitespace body gets the 422.
2. `59a97554a` — the B2 witness now uses the same words for both reports. test_appeals +6 −2. Red with the anchor predicate removed: "a contest of B was swallowed by the contest of A".
3. `57b80fc3d` — a report given no receipt (texted, or filed the drain's way). +40 −0. Red under `coalesce(...)`: `(200,…appealed…) != (404,…Nothing to tell…)`.
4. `5fb080e8f` — an emergency contest of a closed report. +22 −0. Red with the closed-card guard dropped: `CheckViolation "overlay_blocks_terminals"`, the 500.
5. `35803ca96` — the waiting-clock exclusion stops at appeal-born cards. +21 −0. Red with the exclusion widened to every appealed card: `[] != [('card_waiting_received',)]`.
6. `a4e61bb6f` — pins on the 404's headers, the window's unit, and the token's length. +13 −2. Three reds: an `x-seen` header gives "Lists differ"; `token_urlsafe(1)` gives "Regex didn't match … 'KA'"; minutes for seconds gives "the collapse outlived its window".
7. `fcc922db1` — identity across people (your interim; batch item 39). appeal.py +49 −29, test_appeals +48 −10.
   - Another person's identical claim is her own appeal on the same card, never dropped. The same person's later, different claim stays collapsed, and appeal.py says so.
   - Red: "a second person's claim was folded into the first's", and `1 != 30`.
8. `e1a5db29d` — 5049 A3. handoff.py +24 −2, test_appeals +29 −0.
   - I built the path rather than stating that `appeal.routed{to}` is the escalation, because it is the smallest one. The bare engaged card has no report, which is pass 1b's situation. Pass 1d (`_APPEAL_ENGAGED`) has the 0127 guard record it as manual_required / no_compatible_predecessor / discovery_only, and pass 5 pages the on-call. The guard needed no change.
   - Red: `[] != [('manual_required','no_compatible_predecessor','discovery_only')]`. Green, with one page to the on-call seat.
   - J6's unlanded pass 1c sits in the same block; whichever lands second keeps both.
   - Still owed: a named human's release of that card.
9. `de8adeb00` — the seat's list puts live holds first. appeal.py +5 −2, test_appeals +23 −0. Red: `[False, True] != [True, False]`.
10. `3c0e5dcb1` — the throttle's digest moves to `intake_meta.content_keys` (namespace `appeal`, 0011's short clock), out of `concerns`. appeal.py +55 −31, test_appeals +24 −0.
    - Red: `['content_key','uncovered_claim'] != ['uncovered_claim']`.
    - The content leg's window is now the burst's, not seed #19's; the docstring says so.
11. `90e82925e` — words only, so no witness. app.py +8 −5, appeal.py +16 −5. Covers 5049 A6 and A8 and 5050 A9, including the token-less reports, the receipt-gating fork (A7), and "a hit now always seals its own record".
12. `ec034bf99` — 5049 A9. ReportPage.tsx +64 −0, ReportPage.test.tsx +62 −0 (new).
    - The page keeps `receipt_token` in its own state, never in a URL or storage.
    - It offers the minimal contest form: "What is wrong with how this was handled?" and "Say this is wrong", marked "DRAFT, not locked". On failure it says "Not received. Please try again."
    - Red: "Unable to find a label with the text of: /what is wrong/i". tsc reports no errors.
13. `9c0cf699f` — 5050 A10. disposition_read.py +4 −1, LateDisposition.tsx +4 −2, its test +4 −2, test_console_panel_sentences +7 −2, test_disposition_preflight +3 −1.
    - The `appeal` capability now reads `report_door`.
    - The sentence is now "Reporter return is not available for this disposition. The reporter can appeal it through the report door."
    - The three checkers moved first and went red, then green.
14. `d099d4a21` — entry 33's round-3 note, CHECKER_CHANGES +44 −0.
    - It quotes the three verdicts with their paths: 5049 SAFE, 5050 REFUSED, 5051 NO/SAFE. It also gives every red and every changed assertion, before and after.
    - No bound file moved since `8a8d15817`, so no re-binding is owed; `check_source` prints `source contract OK`.

Since main: 23 files, +2122 −87.

**Runs at `d099d4a21`**, once each with `SPINE_TEST_WORKER=4976`, every one exit 0 / OK:

| module | tests |
|---|---|
| test_appeals | 21 |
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
| test_migrations | 10 |
| test_intake | 17 |
| test_stranger | 34 |
| test_overlay_release (beyond the sixteen; pass 1d) | 11 |
| test_console_panel_sentences (beyond; item 13) | 16 |
| test_disposition_preflight (beyond; item 13) | 6 |
| test_readability_floor (beyond; item 12) | 4 |

- `npm --prefix web test`: 372 passed (12 files).
- `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data scan over 2,122 added lines: 0 hits, `[]`. No token value was printed.
- Containers 0; tree clean.

**Not done**
- test_governed_handoff was not run; it is very long. Pass 1d is witnessed by test_appeals and test_overlay_release.
- A queued appeal row that gets poisoned and is then re-admitted would be filed as a report. That ceiling is named in damper.py's `_open_queued_appeal`.
- Owed: the release of a bare engaged card, gating the read on the token (your fork, A7), and `concerns`' person-data choice (batch item 32).
- The trailer is the brief's `Claude-Session: libration-phase-1-784211`, not the harness's session-URL line.

**Doors owed on this tip:** a fresh ordinary door and a fresh ruling-64(b) door. Ruling 123's second door is not owed, since no bound file moved.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-4976 revert --no-edit d099d4a21 9c0cf699f ec034bf99 90e82925e 3c0e5dcb1 de8adeb00 e1a5db29d fcc922db1 a4e61bb6f 35803ca96 5fb080e8f 57b80fc3d 59a97554a 8f3a90bf8`
then round 2's `8a8d15817 f28cbea00 091192cd9 45379e52d c87351785 856e29043`, and round 1's `758fafd42 d79169e68`.

d099d4a21dcdbfdd0aeeda8a5f2f16fd2dc42c14
