*Restored verbatim by the orchestrating hand from door 5064's round-3 SubagentHandback message (DOOR-APPEALS-b round 3, the ruling-64(b) bypass check of the appeals' round 3, `8a8d15817..d099d4a21` on `claude/appeals-4976`; REFUSED on B1 and B2), as the agent's own transcript (its hand-back frame of 20:01:48 UTC = 01:31 IST, 2026-10-12) holds it; extracted at 02:23 IST, 2026-10-14. The hand's first save of this report, at 01:33 IST on 2026-10-12 under `DOOR-APPEALS-b-r3-5064.md`, was overwritten at 07:16 IST that day by the save of the same door's later SAFE read of the appeals' round 5a, which the hand also numbered round 3; that later file keeps its name, and this restore carries the `-refused-` infix. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064: ruling-64(b) bypass check of appeals round 3, `8a8d15817..d099d4a21` (`claude/appeals-4976`)

I am worker 5064. I built none of this and only reported. I wrote nothing in W or in any repository, fetched nothing, pushed nothing and ran no gate. Times are IST, read from `date`: I started at 00:42:35 and finished at 01:29:58 on Mon Oct 12 2026.

**Verdict: REFUSED, on two blocking findings.**
- **B1:** one receipt can open any number of emergency-worded appeals, past a full cap. A round-3 commit removed the one collapse that bounded identical words.
- **B2:** an emergency typed into the new contest box on the member page gets no 911 screen, and no human is paged.

## Measured opening
- **W:** HEAD is `d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce`. `git -C W status --porcelain | wc -l` printed 0 at the end.
  - The maker's report gives the tip as `d099d4a21dcdbfdd0aeeda8a5f2f16fd2dc42c14`. `git cat-file -t` says "could not get object info" for that sha, and `rev-parse --disambiguate=d099d4a21` gives `…b5dea6a8…` (see A11).
- **Exports**, each made with `git archive` under `/private/tmp/claude-501/5064/`:
  - `xtip`: `d099d4a21`, excluding `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`.
  - `xmain`: `a2eed0dfb`, with the same exclusions.
  - `x8a`: `8a8d15817`, `packages web/src` only.
  - Later, a second export of `packages db` at the tip and at `8a8d15817`, for one more drive.
  - `ls xtip/sheets` and `ls xmain/sheets` both answered "No such file". `git ls-tree -r --name-only d099d4a21 | grep -i -E 'DOSSIER|crucible/ANSWERS|(^|/)\.env'` matched nothing (rc=1).
  - Every export was deleted at the end. `ls` answered "No such file or directory".
- **Web dependencies for vitest:** the main checkout's `web/package-lock.json` is byte-equal to the tip's (`cmp` rc=0). I made an APFS clone of its `web/node_modules` into the export (`cp -cR`) and deleted it with the export. The source still lists 109 entries.
- **Containers named 5064:** 0 at the start and 0 at the end.
- **Command forms.**
  - Every unittest ran as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5064 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`, one module per shell call.
  - My drive scripts live in `<session scratchpad>/5064/` and ran as `SPINE_TEST_WORKER=5064 python3 -P -E -B <script> <export> <label>`. Each script puts the export first on `sys.path`.
  - `-I` was impossible: psycopg lives in the user site-packages.
- **Slips, disclosed.**
  - Three early drive calls used `cd <scratch> && python3 …`, a `cd` in a chain. Each took effect (they printed the export's file paths) and wrote nothing in any cwd. Every later call used absolute paths.
  - Three runs were piped to `tail`/`grep`, which hides the exit status: test_console_panel_sentences, test_disposition_preflight, and the round-2 `drive_same` run. unittest printed its own `OK` line for the first two.

## Part 1: `intake/damper.py` (+64/−32 in round 3; +69/−34 since main)
- **Hunks read against main's:**
  - `_APPEAL_COUNT_SQL` is new (`damper.py:553-556`).
  - `window_counts` adds that count to `landed` for `member_web` only (`:581-583`).
  - `submit_report` and the `receipt_token` comment change.
  - `_open_queued_appeal` is new (`:923-933`).
  - `_drain_locked` branches on `"appeal" in payload` (`:976-979`). The report branch below it is byte-identical apart from indentation.
  - Unchanged: `_validate`, `_CLAIM_SQL`, `_BACKLOG_COUNT_SQL`, `readmit_quarantined`, `sweep_unchanneled` and the lock statement.
- **The lock.** The appeal's lock key `f"{tenant_id}:{channel}"` with `channel="member_web"` (`appeal.py:371-372`) is the same string `submit_report` locks (`damper.py:798-799`). By reading, every path takes the `member_web` lock before the `appeal` lock, and anchored appeals take the `appeal` lock alone, so I found no inversion.
- **Main's own witnesses.** `test_damper` on main's bytes: `Ran 57 tests in 30.137s` / `OK` / `exit=0`. On the tip's bytes: `Ran 57 tests in 30.995s` / `OK` / `exit=0`. The file is unchanged since main (`git diff --stat` is empty).
- **Drives** (`drive_damper.py`), main against tip:

| drive | main | tip |
|---|---|---|
| A: 40 varied reports, one window, cap 20 | admitted 20, queued 20; cards +20, overflow +20 | the same |
| B: invisible reports `"   "` and `"​"` | both 500, nothing written | both 500, nothing written |
| C: 40 un-anchored appeals in a fresh window | all 422 | appealed 20, queued 20; cards +20, appeals +20, staging +20, overflow +20 |
| C: 5 reports after those appeals | 5 admitted | 5 queued |
| C: an invisible appeal | 422 | 422 |
| D: 40 anchored emergency contests from one receipt | — | see B1 |
| E: drain of mixed queued rows | — | report/tripwire, appeal/tripwire, appeal/lep_low_confidence, report/normal |
| F: a queued appeal poisoned, then re-admitted | — | filed as a report (below) |

- **Drive F, the poisoned-then-readmitted queued appeal.**
  - I poisoned the row by a direct `UPDATE`, setting `payload->'appeal'` to a string. This stands in for any cause.
  - The drain returned `[]` with overflow −1. The quarantine reason is `undrainable intake_overflow row: AttributeError`, and the payload keys include `'appeal'`.
  - `readmit_quarantined` returned `admitted`, with a `report_id`, a `card_id` and no `appeal_id`.
  - That card's events are `[('quarantine.readmitted',), ('report.received',)]`, and it carries 0 appeals. The report is `('member_web', 'unverified', True)`, where True means the reporter_ref is the appellant's.
  - **For the person:** her contest becomes an ordinary outage report. There is no appeal row, no `appeal.opened` as her own act and no `appeal.routed`, and she is absent from the seat's appeals list. Her words survive in the report, and emergency words would still engage through intake.
- **Answer to part 1: no report path lost a refusal, a count, a lock or a validation it had on main.**
  - The cap drive is identical and the 57 witnesses pass on both.
  - `_validate` still refuses invisible reports. The route maps that refusal to 500, which is the same on main (see A12).
  - The queue's order is the law's order with mixed rows.
  - Re-admitting a report row runs the same code.
  - Reports are now damped sooner, because appeals count as load. That is stricter, not weaker.
  - The loss is on the appeal side. Anchored appeals are counted nowhere (B1), and the new count is an unindexed scan of a permanent table on every arrival (A9).

## Part 2: `triage/handoff.py` (+24/−2, pass 1d)
- **Nominating queries.** The diff adds only `_APPEAL_ENGAGED` (`:877-885`), one nomination loop (`:1547-1548`) and docstring words.
  - Byte-identical: `_UNDISCOVERED`, `_SMS_ONLY_ENGAGED`, `_MOVABLE`, `_OWED`, `_EXPIRED`, `_RECONCILE`, `_RESTORABLE`, `_DUE`, `_UNPAGED` and `_STALE`.
  - Each pass has its own `LIMIT %s`; no budget is shared.
- **Drive** (`drive_handoff.py`, one `sweep(fake=None)`):
  - **Main:** taken `a_texted_danger` and `e_contact_attempted`, both `manual_required / no_compatible_predecessor / discovery_only`. Both were paged to `ops-lead`; `discovered 2`, `pages sent 2`.
  - **Tip:** the same two, plus `h_bare_appeal_engaged`, recorded the same way and paged. `discovered 3`, `pages sent 3`.
  - Not taken on either: `b_web_danger`, `c_reportless_engaged`, `d_reportless_none`, `f_mixed_engaged` and `g_texted_ordinary`. On the tip, `i_web_card_engaged_by_anchored_appeal` and `j_bare_appeal_unengaged` are also not taken.
- **Answer to part 2: no nomination changed for any card that is not a bare engaged appeal card.** `i` matters for B2.

## Part 3: the three moved checkers, and every other test file round 3 touched
- **The touched files.** `git diff --name-status 8a8d15817..d099d4a21 -- packages/spine/tests web/src` lists:
  - M test_appeals.py
  - M test_console_panel_sentences.py
  - M test_disposition_preflight.py
  - A web/src/ReportPage.test.tsx
  - M web/src/ReportPage.tsx
  - M web/src/console/LateDisposition.test.tsx
  - M web/src/console/LateDisposition.tsx
- No instrument directory moved: `git diff --name-status -- evals tools scripts .github db` is empty.
- **Method:** an `ast` walk over each Python file, counting `assert*`, `fail*`, `skipTest`, `subTest`, bare `assert`, `raise AssertionError` and skip decorators, compared as multisets.

| file | sites before → after | what changed | where the note quotes it |
|---|---|---|---|
| test_console_panel_sentences | 35 → 35, none removed or added | data only: `LATE_DISPOSITION_PENDING`'s sentence, in both places; still checked by exact tuple equality (`:1311-1315`) | `CHECKER_CHANGES.md:845`, verbatim |
| test_disposition_preflight | 47 → 47 | one site `…['appeal'],'unavailable')` → `…,'report_door')` | `:846`, verbatim |
| test_appeals (main→tip and 8a8→tip) | 75 → 106 | removed: `len({…appeal_id…}), 1` and `(1, 1, 2)`; replaced by `30`, a card-count of `1`, and `(30, 1, 60)` (the hand's interim); the other 29 added sites are new witnesses | `:839-844`, which also quotes each removed fixture line (`"A was wrong."`/`"B was wrong too."`, `window_seconds: 0`) |

- **LateDisposition.test.tsx, by statement:** `expect(` went from 35 to 36, and test blocks stayed at 12.
  - The fixture's `appeal: 'unavailable'` became `'report_door'`.
  - `toContain('Reporter return and appeal are not available')` became two `toContain`s: `'Reporter return is not available'` and `'The reporter can appeal it through the report door.'`.
  - This matches `:847` verbatim. The product-side `valid()` still accepts exactly one value.
- **Runs at the tip:**
  - test_console_panel_sentences: `Ran 16 tests in 0.146s OK`.
  - test_disposition_preflight: `Ran 6 tests in 34.795s OK`.
  - vitest on ReportPage and LateDisposition: `Test Files 2 passed (2)`, `Tests 21 passed (21)`.
- **Answer to part 3: nothing was loosened without being quoted.** The one loosening is the flood witness moving from 1 to 30 rows. It is quoted with its reason, and its new bound has no witness (A1).

## Part 4: sabotage table
- **Method:**
  - Each sabotage is an exact single-occurrence replacement in `xtip`.
  - It was restored with `git -C W show d099d4a21:<path> > <file>`, and `cmp` printed 0 after every restore. A final `cmp` of all six touched files printed 0.
  - Baselines at the tip: test_appeals `Ran 21 … OK`; test_overlay_release `Ran 11 … OK`; vitest as above.
- **Results:** 19 sabotages. 7 of door 5050's are re-run (S1–S4, S6–S8) and 12 are mine (M1–M7d, M10–M12). 12 turn red and 7 pass green (S3′, M1, M2, M3, M7d, M11, M12).

| id | form | witness | result | what a green means |
|---|---|---|---|---|
| S1 | `coalesce(receipt_token_sha256 = %s, true)` | test_appeals | **RED** (`test_a_report_given_NO_RECEIPT…`) | — |
| S2 | the 404 carries an `x-seen` header | test_appeals | **RED** (headers differ) | — |
| S3′ | the content leg also runs for anchored contests (`joined = _same_words(…)`) | test_appeals | **GREEN** | drive: Dana's contest "Nobody told me." lands on Ana's un-anchored card, not her report's card, and her receipt shows no contest; B2's harm, reached through content (A5) |
| S4 | the window measured in `mins` | test_appeals | **RED** ("the collapse outlived its window") | — |
| S6 | the terminal guard dropped from the anchored engagement | test_appeals | **RED** (ERROR: `CheckViolation … "overlay_blocks_terminals"`, which settles door 5050's inferred cause) | — |
| S7 | the clock exclusion widened to every card with an appeal | test_appeals | **RED** (`[] != [('card_waiting_received',)]`) | — |
| S8 | `token_urlsafe(1)` | test_appeals | **RED** (regex) | — |
| M1 | appeals not counted in `window_counts` | test_appeals | **GREEN** | drive: 40 appeals alone in a window → 40 appealed, 40 rows; door 5050's B1 returns unseen (A1) |
| M2 | the appeal's per-channel lock removed (the count runs unlocked) | test_appeals | **GREEN** | drive: 40 concurrent appeals → 40 appealed (the tip gives 20 appealed, 20 queued); the real cap becomes cap plus workers (A2) |
| M3 | `_validate` skipped for anchored appeals | test_appeals | **GREEN** | drive: an anchored `"   "` → 200 `appealed`, one permanent row with a 3-character description (A3) |
| M4 | a second person's claim joined to the first's card with no `appeal.opened` seal | test_appeals | **RED** (`(30, 1, 31) != (30, 1, 60)`) | — |
| M5 | pass 1d nominates every engaged card | test_appeals; test_overlay_release | GREEN; **RED** (3 failures: W1, W2, W3) | — |
| M5b | pass 1d drops only its appeal clause | test_overlay_release | **RED** (W2 takes the report-less card) | — |
| M6 | the digest written with `expires_at = 'infinity'` | test_appeals | **RED** (`[(False,)] != [(True,)]`) | — |
| M7a | the page keeps the token in `sessionStorage` | ReportPage.test.tsx | **RED** (the storage spread does enumerate under jsdom) | — |
| M7d | the page keeps the token in a year-long cookie | ReportPage.test.tsx | **GREEN** | "never storage" is pinned for the URL, localStorage and sessionStorage only (A6) |
| M10 | the drain files queued appeals as reports | test_appeals | **RED** (`[(0,)] != [(40,)]`) | — |
| M11 | a queued appeal's priority forced to `normal` | test_appeals | **GREEN** | drive: a "someone is trapped" appeal queued past the cap drains last, behind three normal reports (A4) |
| M12 | a queued appeal's reply drops `emergency_redirect` | test_appeals | **GREEN** | drive: the reply to a queued emergency appeal reads `emergency_redirect: False`; that is §5.1a's floor (A4) |

- **What it means for ruling 252's promise and the flood promise (`ARCHITECTURE.md:1090-1097`):**
  - **The flood bound.** The only thing bounding un-anchored floods now is the cap counting appeals, and nothing witnesses it (M1, M2).
  - **Ruling 252's promise.** "Lands as a sealed event on the card" is witnessed for the interim (M4 red). Its anchor-crossing leg (S3′) is not.
  - **Not run:**
    - The narrowest form of pass 1d's sabotage (dropping only `NOT EXISTS reports`). No product path gives a claim-appeal card a report, so I judged it unreachable.
    - Door 5050's S5, which was red at round 2.
    - test_journey_1 under M11 or M12. `grep` finds no queued-appeal leg in it; its one `queued` is a docstring.
- **Combined run, disclosed:** after judging M3, S3′, M11 and M12 each alone against the witnesses, I drove their meanings in one run because their scenarios are disjoint.

## BLOCKING

**B1. One receipt opens any number of emergency-worded appeals, past a full cap, routed to the on-call seat. Round 3 widened this: identical words used to collapse into one appeal and no longer do.**
- **Measured at the tip.**
  - One admitted report's receipt, the campus cap at 20 with an on-call row: 40 contests reading "There is smoke in room N right now." gave `{(200, 'appealed'): 40}`. Appeals +40, `event_staging` +80, `[('routed', 'ops-lead', 40)]`, and 40 distinct appeal ids.
  - Reports filed afterwards gave 19 admitted and 6 queued, so the anchored appeals used no part of the cap.
  - In a second campus whose window was already full (19 admitted, 6 queued), 200 such contests gave `{(200, 'appealed'): 200}`: 200 appeal rows from 1 identity and 200 `appeal.opened` seals. Calm contests from the same receipt collapse: 10 sent, 0 new rows.
  - Main refuses every appeal body with 422.
- **Round 2 against the tip** (`drive_same.py`), 30 identical emergency contests from one receipt, then 30 varied ones:

| | 30 identical | then 30 varied |
|---|---|---|
| round 2 (`8a8d15817`) | 1 row | 31 rows |
| tip | 30 rows | 60 rows |

- **The mechanism.**
  - A hit skips the identity leg (`appeal.py:277`).
  - `3c0e5dcb1` restricted the content leg to un-anchored appeals (`joined = card_id is None and …`, `:294`). Round 2's query kept that leg for anchored appeals (`concerns->>'content_key' = %s`).
  - An anchored appeal returns before the cap is read (`:365-368`).
  - The round-3 text claims a bound that does not hold: `damper.py:549-551` says "Anchored appeals are not counted: each needs a receipt token, and only an admitted report mints one", and `appeal.py:358-359` says it "is bounded by the receipts admitted reports were given".
  - The round-3 note (`CHECKER_CHANGES.md:831`) does not record that `3c0e5dcb1` removed the anchored content leg.
- **What it breaks.**
  - Canon: "a burst from one identity collapses to one reviewable item", "so a scripted flood cannot deny-of-service the tenant's named-humans registry" (`ARCHITECTURE.md:1089-1097`).
  - The damper's own carve-out stands on "the structural cap still binds every one of those reports" (`damper.py:846-853`).
  - Round 3's own hunk makes it worse: every `member_web` arrival runs `_APPEAL_COUNT_SQL` twice under the per-channel lock. That query plans as `Parallel Seq Scan on appeals` (no index exists; the appeals table has only its primary key), and the table is permanent (0112).
  - Measured, with the rows in another campus: `window_counts` takes 1.57 ms at 0 rows, 10.5 ms at 100,000 and 23.88 ms at 400,000. So this uncapped path lets one receipt holder raise every campus's admission cost.
- **What this does not establish:**
  - Throughput under concurrent load; I measured latency per call only.
  - Whether the hand intended a hit to skip every collapse. B4's own words are only "never held behind a quieter appeal".
  - The varied-words form was already present at round 2, and door 5050 did not raise it.
- **Why it blocks:** the charge is "does this let something through that the old instrument refused?", and the answer is a measured yes, on the damper's flood promise.
- **The cure is the hand's to choose.** Options include collapsing a hit into the same identity's open hit appeal, counting anchored appeal rows against the cap, or bounding each receipt; plus an index and a plan test for the new count. This door commissions nothing.

**B2. An emergency typed into the new contest box (`ec034bf99`) gets no 911 screen, and no human is paged.**
- **On main**, danger words sent from this page render the §5.8 `Deflection`, which seals on render (`ReportPage.tsx:122-134`, `:262-272`). That seal moves the card to `contact_attempted`, which pass 1 nominates.
- **At the tip**, `contestIt` reads only `words` and `mark` (`ReportPage.tsx:111-112`) and ignores the reply's `emergency_redirect`.
- **Driven in the export with vitest** (a scratch test, since deleted): a contest reply carrying `emergency_redirect: true` gave `deflection heading rendered: false`. The status read "…You said this was wrong. A named human holds that. DRAFT, not locked".
- **Driven server-side** (`drive_contest.py`): two emergency contests, both answered `200 appealed emergency_redirect: True`.
  - The one left as the page leaves it stayed `engaged`, was taken by no sweep and was paged to nobody.
  - The one given `POST /api/reports/{id}/deflection-rendered` went to `contact_attempted` and was taken (`waiting_proof`).
  - Both appeals sit only as `routed` to `ops-lead`. Sweep drive `i` agrees: not taken.
- **The record.** Door 5049 measured this anchored half at round 2 (A3: "The anchored engaged web card is also not nominated … No appeal surface calls it"). Round 3's note says 5049's A3 is cured by pass 1d (`CHECKER_CHANGES.md:828`), but pass 1d covers only the bare card. Round 3 also shipped the page that makes this anchored path every member's way to contest.
- **What still holds:** the root `SafetyLine` stays in the header (`router.tsx:63-66`), the card is engaged and the hit is sealed.
- **What is not established:** behaviour in a real browser (jsdom only).
- **Why it blocks:** the tripwire's verdict is computed and then dropped on a new path from the member page. A life-safety check this page relied on is skipped.
- **The cure is the hand's to choose**, for example rendering `Deflection` for a contest reply with the report id. This door commissions nothing.

## Advisory
- **A1. M1 passes green: nothing witnesses the core of the B1 cure, that appeals count against the cap.**
  - The witness fills the cap with reports first (`test_appeals.py:269-287`).
  - The flood witness, now 30 rows, runs under a cap of 500 (`:104-105`), so the only bound on identical words is unwitnessed.
  - Under M1, 40 appeals alone in a window all open.
- **A2. M2 passes green: nothing witnesses the appeal's per-channel lock.** Under M2, 40 concurrent appeals → 40 open; at the tip, 20 open and 20 queue.
- **A3. M3 passes green: nothing witnesses validation of anchored appeals.** Under M3, an anchored `"   "` → 200, and the blank is permanent.
- **A4. M11 and M12 pass green: nothing witnesses a queued appeal's priority or its 911 redirect.**
  - At the tip both are right: priority `tripwire_lexicon` and `emergency_redirect: True`.
  - Under the sabotages the emergency appeal drains last and its reply drops the redirect.
- **A5. S3′ passes green: door 5050's S3, in round 3's new code, is closed only against the identity-leg form.** Under S3′ an anchored contest can be moved onto another person's un-anchored card.
- **A6. M7d passes green: a cookie holding the token passes the page witness.** That witness checks the URL, localStorage and sessionStorage only.
- **A7. A poisoned queued appeal is re-admitted as a report** (drive F).
  - The ceiling is named in `damper.py:923-928` and in the maker's report, but not in entry 33's round-3 note.
  - What it means for the person is in part 1.
- **A8. A queued appeal loses the moment it was received.**
  - `_open_queued_appeal` passes no provenance and no arrival time. The payload's `provenance.time` is deleted with the queue row, which is the door-F5 law the report branch keeps (`damper.py:988-995`).
  - The `queued` reply carries no appeal id, so ruling 252's receipt is unreachable for a queued un-anchored appeal.
- **A9. `_APPEAL_COUNT_SQL` is a third hot statement on the arrival path, outside the plan-test regime.**
  - The damper's comment still says "THE TWO HOT STATEMENTS" (`damper.py:478-483`).
  - It plans as `Parallel Seq Scan on appeals`. The maker named it with a ponytail comment (`:551-552`).
  - It feeds B1.
- **A10. Entry 33's round-3 note overstates two cures.**
  - It records 5049's A3 as cured by `e1a5db29d` and omits the anchored half (B2).
  - It does not record that `3c0e5dcb1` removed the anchored content leg (B1).
- **A11. The maker's report gives a full tip sha that names no object in W.**
  - It is reported twice: `…dcdbfdd0aeeda8a5f2f16fd2dc42c14`.
  - The real tip is `d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce`.
- **A12. Invisible-content reports answer 500 on main and on the tip alike.**
  - This answers door 5050's "not driven on main": it is not a regression.
  - The appeal path now maps the same `ValueError` to 422.

## Could not verify
- **Long and wider modules:** test_governed_handoff was not run (long, and not named in my brief), so pass 1d was witnessed only by test_appeals and test_overlay_release. test_journey_1 and test_journey_5 were not run under any sabotage.
- **Other oracles:** I never ran CI's Python 3.12 (only 3.14.3 locally), the full oracle, `archmap --check`, `check_source()` or test_fictional_register.
- **B1's load effect:** I measured latency per call, not throughput under concurrent load.
- **The poisoning:** I simulated it with a direct `UPDATE`. I did not establish any natural cause of poisoning.
- **B2 in a browser:** jsdom only.
- **Intent:** I did not establish whether the hand meant an anchored hit to skip every collapse. My grep of the appeals record finds no adjudication of the anchored flood.
- **Door 5063:** I have not seen its report. I did not re-run the maker's reds or door 5050's S5.

REFUSED
