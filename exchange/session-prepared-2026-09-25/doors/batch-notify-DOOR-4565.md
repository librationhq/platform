# DOOR 4565 — the deletion batch, notify (G3b) share — maker 4554 — the ordinary door

*Door 4565 (Claude Opus 5.5, report-only; written 2026-09-26 00:28 IST, the label read from `date`). I made none of this unit. I wrote nothing in any checkout. Every σ was applied in my own detached throwaway worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4565-batch-notify`, run, and reverted with `git checkout -- <file>`, with the file's sha256 compared before and after. That worktree is now removed (`git worktree remove`, rc 0, `git status --porcelain` 0 lines just before). Worker `4565`, container `spine-intake-test-pg-4565`, removed at the end (`docker rm -f -v` rc 0; `docker ps -a | grep -c pg-4565` → 0). I spawned no agents. My records are under my own session scratchpad, `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4565/`: the driver `sab.py`, every run's `runs/<tag>.{log,json}`, my σ diffs `own/D4565-*.diff`, `suite.py`, `table.py`, `redsearch.py` and `names.json`. That scratchpad is volatile, so this report quotes every line it relies on.*

## 0. The tip and the bytes

- **Pinned.** `git fetch origin` ran at 23:22 IST on 2026-09-25. It gave `origin/claude/batch-notify-4554` = `135e65bc3f8c2f520097fab16d36fd88922d5c85` and `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305`. `git log --oneline -3` on the branch shows `135e65bc tests: the deletion batch, G3b's share — 14 folded, 2 deleted naming E, 45 left` directly on `96a6c051`. That is one commit, as the brief says.
- **The base and the tip carry the same product bytes.** `git diff --stat 96a6c051 135e65bc -- packages/spine/notify packages/spine/criteria packages/spine/worker.py` prints nothing. So every T ran with the worktree at `96a6c051`, where T still exists, and every E ran at `135e65bc`, the maker's bytes.
- **What the commit removes.** 16 `def test_…` lines, exactly the 16 rows the maker acted on, and one module constant, `DAY = …` in `test_cascade.py`. An AST scan finds no name left dangling at the tip: no unused import or top-level name that was not already unused at the base. The only unused import is `json` in `test_cascade_cancel` and `test_send_deferral`, and it is unused at both trees.
- **What the commit adds.** Comment blocks in four E files, plus one SQL read and one `assertEqual` in `test_notice_page`. No product file, no migration and no map change.

## 1. The gate, re-driven

- `git diff --numstat 96a6c051 135e65bc`, verbatim: `0 64 test_cascade.py` · `21 107 test_cascade_cancel.py` · `0 94 test_cascade_wire.py` · `9 0 test_full_loop_rehearsal.py` · `28 0 test_living_loop.py` · `21 0 test_notice_page.py` · `0 52 test_send_deferral.py`. All seven files are under `packages/spine/tests/`, so test files only. This matches the brief.
- `python3 tools/archmap.py --check` run in the worktree at `135e65bc` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. It printed the same line and exit 0 on `git archive` copies of both `135e65bc` and `96a6c051`.
- **`evals/statespec_shards.py` by import.** I imported `discover`/`partition(m, 6)`/`check_complete` over `git archive` trees and did not run `main`. Both trees give `modules 129 shards [22, 22, 22, 21, 21, 21] problems []`. The two partitions are `cmp`-identical (`shards_96a6c051.json`, `shards_135e65bc.json`).
- **Tree cleanliness.** `git status --porcelain` read 0 lines before and after each of my 43 driver runs (asserted by the driver: `clean_after True` in every record), after both suite runs, and before the worktree was removed.

## 2. The table checked (the maker's §1 and §2)

- **All 61 rows reconciled.** 16 acted + 37 LEFT + 6 KEEP + 2 NOT DELETED = 61. The maker's counts hold.
  - 37 LEFT = 27 "not established" + 10 whole-path.
  - 16 acted = 11 comment-only FOLD + 3 assertion-added FOLD + 2 DELETE naming E.
- **16 of 16 acted rows verified against the report.** For each acted row, the cited §2 line is that test's own `**disposition**: **FOLD** …` line, found under its own `####` heading. The cited §5 line names the same test with `→` and an E. Both checks were done by a script over the report's lines.
  - The σ sets the §5 lines give: #1 `003 009`; #2 `009 010 011`; #3 and #5 `010 012 013`; #4 `009`; #7 `003 009 010 050 074 285`; #8 `010 013 074 285`; #10 `010 012 013 025 063 074 285`; #13 `065 285`; #15 `063 065 285`; #17, #18 and #19 `063 285`; #29 `050 074 285`.
  - #25 and #30 read `074 285` and are marked **[whole-path σ only]**.
  - **The E used for #25 and #30.** The report's E for these two is `test_full_loop_rehearsal…` "(and 17 more E\* red on every one of those σ)". The maker named `test_living_loop…ONE_INCIDENT…` (LL) instead. G3b's raw `results/G3b-074…/p2_test_living_loop.json` and `results/G3b-285…/p2_test_living_loop.json` both hold LL as FAIL, so LL is one of the E\* red on both σ.
  - **The DELETE allowance.** The act rests on the report's L2185, "(or, if it proves to be E's already, DELETE naming E)". The report's own §5 head says "DELETE for redundancy (§8.2): none … that comparison was not made at the assertion line". So the assertion comparison behind both DELETEs is the maker's own. I tested it in §4.
- **The "met" readings this share leans on, re-derived.** I searched every surviving raw ledger for the 16 acted names under any key path containing `red`. The ledgers are G1 `4540/ledger/*.json` (427 records), G2a `4541/ledger.json`, G2b `4542/ledger2.jsonl` (280 records), G6a `4538/runs/*/record.json` and `*/_estar.json`, G6b `4539/ledger/*.json`, plus the G4b and G5 JSON that survive. The search tool is `redsearch.py`. A control search with it found the maker's own hits (G6b 071/072 → #9, 203/225 → #37, 205 → #36; G2b 253 → #40).
  - **G6a σ S51.** It is the only other-group σ that reddens any acted row: #13, #15, #17, #18 and #19 (`4538/runs/G6a-S51/estar/test_cascade_cancel.log`, `FAILED (errors=19)`). The named E, `…test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY` (WH), goes red in that same run, so the FOLD condition holds.
  - **G2b σ 253 and 257 (`seal_assessment`).** This function sits in the own C(T) of all 11 acted DB-backed rows (G3b's trace, `4518/revmap.json` `ct`). Neither σ ever ran on those rows: raw phase C for both reads `skipped_after_first_red: [… test_cascade_cancel, … test_cascade_wire, … test_living_loop, … test_send_deferral …]`, and phase B (E\*) is empty. So "G2b … otherwise silent" was not a measurement for these two σ. **I measured them** at the base over the 11 rows plus LL, FL, NP and WH.
    - σ 253: all 11 acted rows ok; LL FAIL (`test_living_loop.py:1046`, `409 != 200`, "no sealed assessment in the harm_correction lineage"), FL ERROR (`:733`, the same refusal). NP and WH ok.
    - σ 257: 15 of 15 ok.
    - So the reading holds, now by measurement.
  - **Where the batch list's "met" readings fail.** The maker's findings hold:
    - G6b's appendix L338–L339 (σ 71, σ 72, `cascade_wire×1`) and L470 plus L492 (σ 203 `[4E]`, σ 225 `[5-]`) contradict the batch list's G6b line, "none reddened them". The raw red lists name #9 and #37.
    - G3a L96, `DR1 … 1/0 (test_send_deferral…UNRATIFIED_urgency_word…)`, contradicts the batch list's "G3a: met" for #26.
    - None of the three rows was deleted, which is right.
- **Mismatches in the maker's table.** They are records only; no act changes. See A1–A3.

## 3. Red-first, re-driven on all 16 acted rows (every FOLD and both DELETEs)

T ran at `96a6c051`, and E ran at both trees. Lines are copied from my run records by `table.py`, with UUIDs elided. The σ are G3b's own diffs (`4518/diffs/G3b-<σ>-*.diff`), each one hunk, checked by the driver. **All 40 σ runs restored their file:** sha256 before equals after, `restored True`, `clean True`. For example `cascade.py` goes 67d2ee066a6818b1 → σ → 67d2ee066a6818b1, `send.py` 10034e354ba8202a → σ → 10034e354ba8202a, and `templates.py` b8066ebc9d5b1f3e → σ → b8066ebc9d5b1f3e.

Abbreviations for the named E:
- LL = `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`
- FL = `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`
- NP = `test_notice_page.NoticePage.test_an_EMAIL_row_at_DISPATCHED_is_INSIDE_the_window_TOO`
- WH = `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY`

| row | σ | T at `96a6c051` (failing line) | named E at `96a6c051` | named E on the maker's bytes `135e65bc` |
|---|---|---|---|---|
| #1 | 003 | FAIL `test_cascade.py:102` `None != …21:15… : the fallback did not wait the cascade window` | LL FAIL `:899` `['loop-okafor@example.edu', …] != []` | LL FAIL `:920` (same) |
| #1 | 009 | FAIL `test_cascade.py:100` `… is not None : a routine notice was held in the afternoon` | LL FAIL `:889` `[] != ['+15550151', '+15550152', '+15550154']` | LL FAIL `:900` (same) |
| #2 | 009 | FAIL `test_cascade.py:146` `… is not None : an unclassified notice was held` | LL FAIL `:889` (as above) | LL FAIL `:900` |
| #2 | 011 | FAIL `test_cascade.py:146` `… 15:00 … is not None : an unclassified notice was held` | FL ERROR `:677` `ValueError: this campus has no configured timezone … refusing to send a holdable notice on a guessed clock` | FL ERROR `:686` (same) |
| #3 | 012 | FAIL `test_cascade.py:67` (urgency='urgent') `email was held for an urgent notice at 2:14 AM` | NP FAIL `:710` `1 != 0 : a scanner's fetch one second after the ESP accept was counted` (a different law) | NP FAIL `:723` `'queued' != 'dispatched'` (the moved assertion) |
| #3 | 013 | FAIL `test_cascade.py:67` (urgency='urgent') `sms was held for an urgent notice at 2:14 AM` | NP ERROR `_sent_notice` `:240` (the no-clock refusal) | NP ERROR `:718`→`:240` (same) |
| #4 | 009 | FAIL `test_cascade.py:229` `… is not None : 08:01 local was treated as quiet hours` | LL FAIL `:889` | LL FAIL `:900` |
| #5 | 012 | FAIL `test_cascade.py:139` `… is not None` | NP FAIL `:710` (a different law) | NP FAIL `:723` `'queued' != 'dispatched'` |
| #5 | 013 | FAIL `test_cascade.py:137` `True is not false : a missing timezone blocked an URGENT notice` | NP ERROR `:240` (no-clock refusal) | NP ERROR `:718`→`:240` |
| #7 | 003 | FAIL `test_cascade_wire.py:263` `… not greater than … : the fallback does not trail the held primary` | LL FAIL `:899` | LL FAIL `:920` |
| #7 | 009 | FAIL `test_cascade_wire.py:263` (same) | LL FAIL `:889` | LL FAIL `:900` |
| #7 | 050 | FAIL `test_cascade_wire.py:253` `['+15550161'] != []` | LL FAIL `:899` | LL FAIL `:920` |
| #8 | 013 | ERROR `test_cascade_wire.py:472` `ValueError: this campus has no configured timezone …` | NP ERROR `:240` (the same refusal) | NP ERROR `:718`→`:240` |
| #10 | 012 | FAIL `test_cascade_wire.py:604` `['queued', 'gateway_accepted'] != ['dispatched', 'gateway_accepted']` | NP FAIL `:710` (a different law) | NP FAIL `:723` `'queued' != 'dispatched'` |
| #10 | 013 | **ok (green)** at 23:33 IST, which is about 11:03 in Los Angeles (concern 1) | NP ERROR `:240` | NP ERROR `:718`→`:240` |
| #10 | 025 | FAIL `test_cascade_wire.py:604` `['gateway_accepted', 'gateway_accepted'] != ['dispatched', …]` | LL FAIL `:915` (the email rung dict) | LL FAIL `:943` |
| #10 | 063 | ERROR `test_cascade_wire.py:613` `RaiseException: … may not move dispatched → carrier_delivered` | WH ERROR `_hook` `:572` (the same refusal) | WH ERROR `:659`→`_hook :474` (same) |
| #13 | 065 | FAIL `test_cascade_cancel.py:483` `2 != 1 : the duplicate bounce grew the chain` | WH FAIL `:757` `4 != 1 : the ESP's retries grew the chain` | WH FAIL `:671` (same) |
| #15 | 063 | ERROR `test_cascade_cancel.py:496` (the schema refusal above) | WH ERROR `:572` | WH ERROR `:659`→`:474` |
| #15 | 065 | FAIL `test_cascade_cancel.py:508` `2 != 1 : a retried delivery event sealed a second state change` | WH FAIL `:757` | WH FAIL `:671` |
| #17 | 063 | ERROR `test_cascade_cancel.py:560` (the schema refusal) | WH ERROR `:572` | WH ERROR `:659`→`:474` |
| #18 | 063 | ERROR `test_cascade_cancel.py:292` (the schema refusal) | WH ERROR `:572` | WH ERROR `:659`→`:474` |
| #19 | 063 | ERROR `test_cascade_cancel.py:572` (the schema refusal) | WH ERROR `:572` | WH ERROR `:659`→`:474` |
| #25 | 074 | ERROR `test_send_deferral.py:170` `ValueError: the sms seam declares no visible \`wire\`` | LL FAIL `:693` `{'dispatch': "ValueError: the sms seam dec…"} != {}` | LL FAIL `:693` |
| #25 | 285 | ERROR `test_send_deferral.py:119` (`_dispatching_notice`) `NoLawfulTemplate: … 'instruction' …` | LL FAIL `:695` `0 != 1 : the beat understood a card and drafted nothing` | LL FAIL `:695` |
| #29 | 050 | FAIL `test_send_deferral.py:154` `['+15550150'] != []` | LL FAIL `:899` | LL FAIL `:920` |
| #30 | 074 | ERROR `test_send_deferral.py:230` (the seam refusal) | LL FAIL `:693` | LL FAIL `:693` |
| #30 | 285 | ERROR `test_send_deferral.py:119` (NoLawfulTemplate) | LL FAIL `:695` | LL FAIL `:695` |

Each named E goes red under the σ that reddened T, on the maker's bytes as at the base, and on the same property. The one exception is σ 012 against NP: before the fold NP went red only at the window count, a different law, and the fold's added check is what now makes it red on T's property (`:723`). These lines agree with the maker's §4.1 and §4.2 line for line.

The whole-path σ 074 and 285 redden LL at the journey's start (`:693`, `:695`), not at the deferral property. That is the report's own "[whole-path σ only]" caveat (L2185). The DELETE rests on the maker's assertion comparison, which I tested in §4.

## 4. The folds' teeth (sabotages of my own, none of them the maker's)

- **The moved assertion, `test_notice_page.py:718–723`.** My σ D4565-A changes `cascade.py:194` from `offset = 0 if parallel else cascade_window_minutes * i` to `offset = cascade_window_minutes * i`, so every leg staggers.
  - At the tip: NP FAIL `:723` `AssertionError: 'queued' != 'dispatched'`. **The assertion has teeth.**
  - At the base the same σ reddens #3 (both subTests), #5 and #10 (`:604`).
- **The two DELETEs (the maker says LL's N2 leg carries both).**
  - My σ D4565-D changes `send.py:923`, the drive filter, from `deferred_until <= now()` to `deferred_until <= now() - interval '5 minutes'`.
    - At the base: #25 FAIL `test_send_deferral.py:172` `'+15550151' not found in [] : an ELAPSED deferral was treated as a hold`.
    - At the tip: LL FAIL `:929` `[] != ['loop-okafor@example.edu', …]`.
    - **#25's clock property is carried by LL.** The kept `test_A_HELD_ROW_IS_RELEASED…` also goes red.
  - #30's property is a two-layer guard: the sweep's scan and the drive's filter, as its own deleted docstring said. No one-hunk σ reaches it alone. G3b σ 050 (the drive filter) reddens LL `:920` while #30 stays green, so LL witnesses more there than #30 did.
  - My σ D4565-E (`resume_send` refuses a `dispatching` notice) reddens #25 and #29 at the base, but only by breaking their vehicle: the fixture drives `_drive_queued` through `resume_send` by design, `test_send_deferral.py:127–133`. So E is informative only, and I did not widen it.
- **The ceilings the fold comments name** (`ponytail:` at LL `:897`, `:917`, `:940`, FL `:683`, NP `:715`, WH `:656`, `:669`). I aimed one σ at each ceiling with a behavioural stake:
  - **σ D4565-C** (`send.py:1556`, `if to == "carrier_delivered":` → `if status == "delivered":`). The deleted #17 FAILs at the base: `test_cascade_cancel.py:564` `'endpoint_suppressed' != 'queued'`. At the tip, `Ran 86 tests … OK` over every module that reaches `record_dlr`: `test_cascade_cancel`, `test_cascade_wire`, `test_full_loop_rehearsal`, `test_journey_1_member_reports`, `test_send_worker`, `test_notice_page`, plus LL. This is **B1**.
  - **σ D4565-B** (`cascade.py:78`, `PARALLEL = frozenset({"urgent", "critical"})` → `frozenset({"urgent"})`). The deleted #3 FAILs at the base: `test_cascade.py:67` (urgency='critical') `email was held for an critical notice at 2:14 AM`. At the tip, `Ran 161 tests … OK` plus `Ran 191 tests … OK` over 28 modules, which is every module that drives a send or runs `plan_channels`. This is **B2**.
  - **σ D4565-F** (`send.py:215–216`, `COALESCE(accepted_at, CASE …)` → `COALESCE(CASE …, accepted_at)`: the worker re-stamps the accept moment on the MX answer). The deleted #10 ERRORs at the base: `test_cascade_wire.py:613` `RaiseException: delivery <uuid>: the accept moment was … — it … fills once, because a later provider event is not a second accept`. At the tip, `Ran 28 … OK`, `Ran 18 … OK` (the whole of `test_notice_page`) and `Ran 25 … OK` over the same record_dlr-reaching modules plus the four journeys. This is **B3**.
  - **σ D4565-G** (`send.py:1346`, `("email", "delivered", "dispatched"): "gateway_accepted"` → `"dispatched"`: an MX accept never lands). The deleted #10, #17, #18 and #19 all FAIL at the base: `'dispatched' != 'gateway_accepted'`. At the tip WH stays **green**, but two carved KEEP tests still go red: `test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal` `:552` and `test_the_WEBHOOK_IS_NOT_AN_ENUMERATION_ORACLE` `:492`. Detection is preserved, so this is A4.

## 5. The LEFT rows (five checked for the stated reason; all hold)

- **#6 `test_cascade_wire…NO_email_adapter…` (fixture routing).** The named E, FL, never passes an `email_adapter` to `run_send`. Its `run_send(` calls at `:686`, `:763`, `:943` and `:955` carry none. Its own header says "**The BOUNCE webhook `/webhooks/email/events` is not crossed at all**" (`test_full_loop_rehearsal.py:100`). It cannot carry an email-row assertion without a new fixture. The reason holds.
- **#11 `…BOUNCE_AFTER_carrier_delivered…` (ledger).** Raw `4539/ledger/G6b-171-….json` has red `test_cascade_cancel` `[test_a_BOUNCE_AFTER_carrier_delivered_dies_LOUDLY_at_the_SCHEMA]`. The record has no `ecore` key, so the E\*-core was not run. The appendix at L438 reads `[7-] … cascade_cancel×1`. Not established. The reason holds.
- **#20 `test_send_worker…DECLARED_ONLY…` (report).** G3a's C4 row reads `(c: typed line not in the artifact) 36, 3/0 …APPROVAL_binds_selection_line_and_RENDERED_body (+2 test_send_worker)`. Two unnamed `test_send_worker` tests are red with E\* 0, and G3a's scratch is lost. Leaving all five `test_send_worker` rows is right. The reason holds.
- **#40 `test_confession…SECOND_confession…` (raw ledger and renderer).** Raw G2b σ 253 reads `C test_confession Ran 53 tests … FAILED (failures=2, errors=34)` with 36 red and phase B empty. `4542/render_ledger.py:42` prints only `Cred[0]`. The reason holds.
  - I have since run σ 253 myself: LL and FL go red on it (§2). So σ 253 alone cannot make #40–#49 KEEP.
  - Their status still rests on the other σ that redden `test_confession` tests with E\* 0 (G2b 257 → #44; G3a F6, F7 and C15, unnamed). So "not established" stands.
- **#50 `test_restore_reach…HIGH_NEED…` (ledger).** Raw G6b σ 174, 175, 176 and 179 each list it red. None carries an `ecore` key. The appendix at L441–L443 reads `[3-]` and at L446 `[2-]`. The reason holds.

## 6. The maker's open concerns, judged

1. **σ 013's wall-clock dependence (#10): confirmed, and the fold does not rest on it.**
   - Under σ 013 at 23:33 IST, #10 was ok, while #3, #5 and #8 were red.
   - #10 never calls `_set_quiet`, so it meets the seeded live window (22:00–07:00 in America/Los_Angeles; G6b L220 `the live quiet_hours 22:00–07:00 (0082:11)`). σ 013 only holds its urgent notice inside those hours.
   - The three clock-independent σ all redden E on the maker's bytes: 012 (NP `:723`), 025 (LL `:943`) and 063 (WH `:659`→`:474`).
   - The other acted rows σ 013 reddens are deterministic: #3 and #5 pass fixed `now`, and #8 has no campus clock.
   - But #10 carried one more property no G3b σ exercised: B3.
2. **G6b's rows 071, 072, 203 and 225: confirmed** in the appendix (L338, L339, L470, L492) and in the raw red lists. Leaving #9 and #37 is right.
   - #37 is KEEP on σ 203 with G6b's E\*-core green. Raw `ecore`: `test_living_loop (0, 0)`, `test_walk_join (0, 0)`, `test_full_loop_rehearsal (0, 0)`. That is G6b's three-module core, not the whole E\*, but it only matters for a deletion.
3. **G2b's renderer: confirmed**, and it was worse than stated. For σ 253 and 257, phase C stopped at `test_confession` and skipped the acted modules and E\*. I ran both over the 11 acted rows: green (§2).
4. **The 11 rows on "silent → met": all 11 rest on that reading alone for G5, and five also for G4a and G4b.**
   - G5's functions in each row's own C(T) are `tenancy.py::_canonical` and `tenancy.py::assert_session_tenant` (G3b trace `ct`). No surviving σ record from any group sabotages them.
   - #13, #15, #17, #18 and #19 also hold G4a (53 or 59) and G4b (30) functions, and no σ record survives for them either.
   - #7, #8, #10, #25, #29 and #30 hold no G4a or G4b function.
   - The maker gave G4b "Silent → met" as if measured. G4b's report is re-emitted after the loss too ("the ledger … (in the lost scratch; not re-derived)"). See A3.
5. **The added SQL read in `test_notice_page`: harmless.** It has the same shape as the file's own `_fetch_record` (`test_notice_page.py:656–661`). `check_landing` reports person-data clean. `test_suite_integrity`, `test_capability_ledger` and `test_archmap` ran green at the tip together: `Ran 22 tests … OK`.
6. **The ceilings: what is gone from the suite.**
   - What the fold comments name as gone:
     - the reason texts: "staggered" on the stagger leg, the immediate leg's `None`, and FL's "unclassified";
     - the window's minute arithmetic and the 08:01 boundary (#4);
     - the held row's `queued` state and the `deferred` count (#29);
     - `accepted_at` stamped once and never re-dated (#10);
     - the `critical` sub-case of PARALLEL (#3);
     - a queued SMS sibling surviving an MX accept (#17);
     - the retried row's unchanged clock (#15);
     - a duplicate bounce's log silence (#13).
   - Three of these have signal by doctrine §1, and nothing at the tip catches them: B1, B2 and B3.
   - Not in any ceiling: WH's comment says the first Delivery "lands ONE rung up", but WH never reads the row. See A4.
7. **The trailer form: fine.** `check_landing` parsed the trailers ("135e65b declares: unattended · rulings 89 99 110 · …"). The form is the brief's own.
8. **The `cd /tmp &&` chain: disclosed and not verifiable beyond the disclosure.** The committed bytes agree with everything the maker claims of them (the sha, the numstat, the revert). No effect on the landing. I made the same slip twice; see §8.

## 7. The suite after (one process, in the shard partition's order at n = 6)

- **Order.** The partition places the seven touched modules at shard 1 pos 17 `test_send_deferral`, shard 3 pos 2 `test_cascade`, shard 4 pos 2 `test_cascade_cancel`, shard 5 pos 2 `test_cascade_wire`, shard 5 pos 8 `test_full_loop_rehearsal`, shard 6 pos 10 `test_living_loop` and shard 6 pos 11 `test_notice_page`. `suite.py` ran them in that order, in one process, with `SPINE_TEST_WORKER=4565`.
- **Ran N, before (`96a6c051`) → after (`135e65bc`):**
  - `test_send_deferral` 9 → 6
  - `test_cascade` 14 → 9
  - `test_cascade_cancel` 22 → 17
  - `test_cascade_wire` 12 → 9
  - `test_full_loop_rehearsal` 1 → 1
  - `test_living_loop` 20 → 20
  - `test_notice_page` 18 → 18
  - **Total 96 → 80 (−16).** Every module read `OK` at both trees. Every figure equals the maker's.
- **Nothing left running.** `pgrep` over my scripts matched nothing, and my container was removed.

## 8. The walls

- **Fictional data only.** `check_landing` reported `person-data: ✓ clean over 79 added line(s) in 4 file(s)` (exit 0, "all five checks clean", not a could-not-judge). Its sealed-set check reported `✓ none of the 12 sealed paths touched, no never-open lane touched`, and I read `tools/session.py`'s `SEALED` list: none of the seven files is on it. `python3 evals/check_landing.py --base origin/main --head HEAD` ran as its own command, by absolute path, in the throwaway worktree.
- **Nothing walled opened.** I opened nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, any `.env` or the vault. My searches ran over the scratchpad's investigation reports and raw ledgers, and over `git grep … -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env'`. No walled line printed.
- **My own slips, disclosed.** Twice I began a read-only command chain with a `cd`: `cd <my scratch> 2>/dev/null; python3 …` and `cd /private/tmp 2>/dev/null; python3 - <<EOF`. Both used absolute paths throughout, wrote nothing but one edit to my own `sab.py`, and touched no checkout. That is still the §3.20 shape.

## 9. The register entry the maker proposes

The report proposes no register text as such. It gives the revert line ("`git revert 135e65bc…` — restores all 16 deleted tests, removes the fold comments, the `ponytail:` lines and the one added check"), the counts, and the commit body. Checked against the bytes:
- `git revert --no-commit 135e65bc` in the throwaway worktree gave `git diff --cached --stat 96a6c051` empty (the base tree, exactly) and a numstat of `+317 −79` against the tip; `git revert --abort` followed.
- 16 tests: true. 14 folded (11 comment-only + 3 assertion-added) and 2 DELETE: true to the diff. The counts and the revert hold. What it misses is in A6.

## BLOCKING

**B1. The fold of `test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling` (#17) deletes the suite's only witness of a person-reach law.** A one-hunk sabotage of its covered code shows it had signal.
- My σ D4565-C is `packages/spine/notify/send.py:1556` `if to == "carrier_delivered":` → `if status == "delivered":`. The product's own comment names exactly this change as the defect this test measures: `send.py:1570–1573` "This test read `status == "delivered"`, which … would have silently extended the law: an MX 250 would have cancelled a queued SMS. It must not."
- It reddens T at the base: `test_cascade_cancel.py:564` `AssertionError: 'endpoint_suppressed' != 'queued'`.
- At the tip it leaves the named E (WH) green, together with every other test in every module that can reach `record_dlr`: `Ran 86 tests … OK`. Its only product caller is the `/webhooks/email/events` route (`api/app.py:792`), and the only test modules that call it or post to it are the seven I ran.
- WH cannot see the property: its fixture `_email_leg("hookcmp", "dispatched", endpoint=…)` (`test_cascade_cancel.py:643–644`) mints no SMS sibling.
- By doctrine §1, T has signal: S1, σ D4565-C reddens it; S2, no E\* refuses σ. §3's table then says KEEP. The fold's own `ponytail:` (`test_cascade_cancel.py:656–658`) concedes the property "is not carried".
- The behaviour lost is the trade the canon forbids: the docstring of the deleted test says cancelling "trades a DUPLICATE (canon: tolerated) for a possible DROP (canon: *'this machine does not take that trade for anyone'*)".
- The cure is the orchestrator's to dispatch, not mine: either restore #17, or give WH or another E\* a queued SMS sibling and assert it survives the MX accept, red-first on D4565-C.

**B2. The fold of `test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window` (#3) moved only its `urgent` sub-case. The `critical` sub-case had signal and nothing now carries it.**
- My σ D4565-B is `packages/spine/notify/cascade.py:78` `PARALLEL = frozenset({"urgent", "critical"})` → `frozenset({"urgent"})`. The ruled law is at `cascade.py:66–77`: "urgent/safety = parallel"; `critical` sits above `urgent` in the bounded enum.
- It reddens T at the base: `test_cascade.py:67` (urgency='critical') `AssertionError: … is not None : email was held for an critical notice at 2:14 AM`.
- At the tip it leaves green every module that drives a send or runs `plan_channels`: `Ran 161 tests … OK` over 15 modules and `Ran 191 tests … OK` over 13 more. The 15 are `test_cascade`, `test_cascade_wire`, `test_confession`, `test_full_loop_rehearsal`, `test_policy_floors`, `test_notice_page`, `test_living_loop`, `test_send_worker`, the four journeys, `test_channel_suppressions`, `test_consent_carveout` and `test_revoked_during_hold`. The 13 are `test_console_freeze`, `…notices`, `…reject`, `test_epoch_hold`, `test_health_seam`, `test_lifecycle`, `test_proof_chain`, `test_q34_q35`, `test_restore_reach`, `test_send_deferral`, `test_stop_during_hold`, `test_terminal_organ` and `test_worker_seams`. The only critical notice among them, in `test_policy_floors.py:375`, is SMS-only.
- By §1, #3 has signal and the table says KEEP, or the critical sub-case moves into E. The fold's `ponytail:` (`test_notice_page.py:715–717`) concedes "`urgent` only — the `critical` sub-case … met no σ and are not carried".
- The behaviour lost: a critical notice's second channel staggered behind the first, and no test would say so.

**B3. The fold of `test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED` (#10) deletes the only test that walks a really-sent email row through an MX answer. A sabotage that makes every such answer fail goes unseen at the tip.**
- My σ D4565-F is `packages/spine/notify/send.py:215–216` `COALESCE(accepted_at, CASE WHEN … THEN now() END)` → `COALESCE(CASE WHEN … THEN now() END, accepted_at)`: the worker re-stamps the accept moment on the MX's `gateway_accepted`.
- On a really-sent row, 0089's trigger refuses the re-stamp (`0089_the_accept_moment_stops_moving.sql:109–110`), so the MX answer never lands.
- It reddens T at the base: `test_cascade_wire.py:613` `psycopg.errors.RaiseException: delivery <uuid>: the accept moment was … — it is the anchor a suppression window measures from and it fills once, because a later provider event is not a second accept`.
- At the tip every module that reaches `record_dlr` stays green, plus the whole of `test_notice_page` and the four journeys: `Ran 28 … OK`, `Ran 18 … OK`, `Ran 25 … OK`.
- WH and the other `test_cascade_cancel` tests insert their email rows with no `accepted_at`, so the trigger never fires for them. NP's MX test fakes the answer with a direct `UPDATE` (`test_notice_page.py`, `test_the_MX_ANSWER_does_NOT_RE_OPEN_the_window`).
- By §1, #10 has signal on D4565-F and the table says KEEP. This is exactly the maker's own ceiling at `test_living_loop.py:940–943`: "its `accepted_at` stamped once and never re-dated … is not carried; 0089's schema refusal stands, and a σ past it, E\* green, brings it back".

## Advisory

- **A1. The maker's table says "no other group names it (… G6a …)" for #13, #15, #17, #18 and #19. G6a's σ S51 names all five red.**
  - The evidence is `4538/runs/G6a-S51/estar/test_cascade_cancel.log`, `FAILED (errors=19)`.
  - WH is red in the same run, so the FOLD condition still holds. Only the words are wrong.
- **A2. G2b's "otherwise silent" was not a measurement for σ 253 and 257.**
  - Both σ touch `seal_assessment`, which is in the own C(T) of all 11 acted DB-backed rows. Phase C skipped the acted modules and E\* after the first red module.
  - I closed it by measurement: all 11 rows green on both σ; LL `:1046` and FL `:733` red on σ 253 (§2).
  - The batch list's "the hand takes the conditions as met where the read ledgers are silent" should not treat a skipped phase as silence.
- **A3. G4b belongs with G4a and G5 as "silent by name".**
  - G4b's report is re-emitted after the loss, and its ledger is "(in the lost scratch; not re-derived)".
  - Its 30 functions sit in C(T) of #13, #15, #17, #18 and #19. The maker's §2 lists G4b as "Silent → met" without the "hand's reading" disclosure it gives G4a and G5.
- **A4. WH's fold comment says its first Delivery "lands ONE rung up" (`test_cascade_cancel.py:646–648`), but WH never reads the row's state after it.**
  - Under my σ D4565-G (an MX accept never lands), WH stays green at the tip. The deleted #10, #17, #18 and #19 all go red at the base on `'dispatched' != 'gateway_accepted'`.
  - Detection survives in two carved KEEP tests that are not E\*: `test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal` (`:552`) and `test_the_WEBHOOK_IS_NOT_AN_ENUMERATION_ORACLE` (`:492`). So no product failure goes unseen.
  - By §1's letter (S2 is about E\* only), #18 and #19 carried signal on D4565-G. Either the comment is corrected, or WH asserts `gateway_accepted` after the first Delivery.
- **A5. A kept test's docstring now points at a deleted control.**
  - The docstring of `test_cascade_wire.CascadeWire.test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW` says, at `test_cascade_wire.py:267–269`: "The control is `test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end` above: same class, same window, both legs held". That test (#7) is deleted, so the sentence is false at the tip, and the harm test lost the control its author named.
  - PR-17 does not cover it by name: the brief limits PR-17 to G8's eight and G7's fourteen. Whether PR-17's principle, "a can-it-fail control … lives or dies with the guard it certifies", reaches #7 is the orchestrator's call.
- **A6. For the register entry.**
  - The revert line omits the `DAY` constant, which the revert restores too.
  - The commit body shortens the second DELETE's name to "release_sweep_LEAVES_A_ROW_NOT_YET_DUE". The full name is `test_the_release_sweep_LEAVES_A_ROW_THAT_IS_NOT_YET_DUE`. The register should carry both DELETEs' full names.
  - The register should also carry their E as LL, the one the maker named, with the report's first-named E, FL, beside it. The DELETE rests on the maker's own assertion comparison (report §5: "DELETE for redundancy … none"; L2185's allowance).
- **A7. The maker's report quotes the attribution address literally twice (§4.4, §6 item 7).**
  - Its evidence-branch copy is `exchange/session-prepared-2026-09-25/makers/batch-notify-MAKER-4554.md` on `claude/checkpoint-continuation-20260923`; `git show … | grep -c` gives 2.
  - `test_fictional_register.py:208` exempts that address only under `evidence/`. If this copy ever lands on `main` outside `evidence/`, the person-data register reds. It is not on `main` today (`git ls-tree origin/main -- exchange/session-prepared-2026-09-25/` is empty).
- **A8. The G3b disposition list for these rows is catalogue-bounded, and the doors are where that bound shows.**
  - The maker followed the report exactly, and every fold carries its E red on the group's σ (§3).
  - B1–B3 come from σ the catalogue lacked, aimed at the properties the fold comments themselves name as not carried.
  - The other `ponytail:` ceilings (the reason texts, the 08:01 boundary, the `queued`/`deferred` state after a resume, the retried row's clock, a duplicate bounce's log silence) were not probed by me. They are named in Could not verify.

## Could not verify

- **The rest of the E\* set under my own σ.** I did not run all 195 E\* under D4565-B, -C or -F. I ran every E\* in every module that reaches the sabotaged function. That set is G3b's reverse map at `30c6f776` (`record_dlr` → WH only; `plan_channels` and `_drive_queued` → FL, LL×4, NP×14–15) plus a `git grep` at `135e65bc` for `run_send|plan_channels|release_deferred|resume_send|beat(` and `record_dlr|webhooks/email/events`. A test reaching those functions by a path neither the trace nor the grep sees would escape me. I did not re-trace at `135e65bc`.
- **G4a, G4b and G5 per-test reds.** Their ledgers are lost, so the "met" for the 11 rows in concern 4 rests on the hand's reading for those groups. G3a's per-test reds exist only as its report prints them. Unnamed counts there name no acted module.
- **The other ceilings.** The reason texts, the 08:01 boundary, the held row's `queued` state and `deferred` count after a resume, the retried row's unchanged clock, and a duplicate bounce's log silence: I did not sabotage these, so whether each had signal is not established.
- **The maker's `cd /tmp &&` chain.** I cannot verify it beyond the maker's disclosure; there is no transcript.
- **CI.** I ran nothing on CI's interpreter. Every run here is Python 3.14.3 locally; CI pins 3.12.

## Cost

- **Tokens:** about 460,000 by this session's context counter (15,000,000 at the brief → about 14,540,000 at this write).
- **Tool uses:** about 160.
- **Wall:** 23:22 IST 2026-09-25 → about 00:30 IST 2026-09-26, about 68 minutes.
- **Machine:** 43 driver runs, 40 of them with a σ applied and restored (sha-compared, clean after each), and 2 one-process suite runs. That is about 50 minutes of test wall-clock, all serial on worker 4565.
- **Agents:** none spawned; nothing delegated.

REFUSED
