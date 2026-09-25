# DOOR 4570 — the deletion batch, console share (G4a · G4b · G8), maker 4556: the ordinary door

*Door 4570 (Opus 5.5). I made nothing in this unit. I spawned no agents and wrote nothing to `main` or to the branch. The work was done in a throwaway detached worktree (`/Users/deepankerseth/Work/.libration-platform-worktrees/door-4570-batch-console`) with worker `4570` and container `spine-intake-test-pg-4570`; both are removed. My scratch evidence, which is volatile, is under `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4570/`: the drivers `sigma.py`, `suite.py`, `suite.sh`, `combined.sh`, the run specs `runs_*.json`, and `runs/ledger.jsonl` with one `.diff` and one `.log` per run.*

## 1 · The tip and the bytes

- `git fetch origin` then `git rev-parse origin/claude/batch-console-4556 origin/main` → `e163e359f45d0aa27484d92a0f822b8fed6c3bb4` and `96a6c05129f70a03cc4f224ec58ea096cd113305`, at 2026-09-25T18:03:32Z and again mid-review (unchanged). `git log --format='%H %P' -1 e163e359` → parent `96a6c051…`: one commit on `origin/main`.
- **The gate, re-driven.** `git diff --numstat 96a6c051 e163e359`:
  ```
  0	30	packages/spine/tests/test_api.py
  0	231	packages/spine/tests/test_console.py
  0	14	packages/spine/tests/test_console_approve.py
  35	147	packages/spine/tests/test_console_escalations.py
  17	35	packages/spine/tests/test_console_holds.py
  38	2	packages/spine/tests/test_console_instruction.py
  0	37	packages/spine/tests/test_console_lexicon.py
  6	95	packages/spine/tests/test_console_notices.py
  0	10	packages/spine/tests/test_console_panel_sentences.py
  33	0	packages/spine/tests/test_full_loop_rehearsal.py
  20	0	packages/spine/tests/test_living_loop.py
  0	11	packages/spine/tests/test_member_surface_floor.py
  4	32	packages/spine/tests/test_stale_clock.py
  4	25	packages/spine/tests/test_verification.py
  0	9	web/src/console/CaseRoom.test.tsx
  ```
  That is test files only: 14 Python test modules and one vitest file, `15 files changed, 157 insertions(+), 678 deletions(-)`. There is no product file, no migration and no map change.
- `python3 tools/archmap.py --check` at the tip → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap exit 0`. It ran again at the end with the same result (§8).
- `git status --porcelain` in my worktree after every run, the final one included, printed nothing (`porcelain-lines 0`; the driver asserts it after each σ).
- The trailers (`git log -1 --format=%B e163e359 | git interpret-trailers --parse`) form one contiguous block: `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051`, `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>`, `Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N`. The maker discloses its "(1M context)" deviation from the brief.

## 2 · The table checked

**45 of 45 rows checked** against their source lines (G8 §6 `dispositions-G8-INV-4521.md:618-629` and its table rows :213, :477, :479, :505, :513; G4a §5 `dispositions-G4a-INV-4543.md:1465-1499`; G4a's reading of G4b's batch `:1443-1459`; G4b §5 `dispositions-G4b-INV-4519.md:1324-1339`, §4 DELETE-IF `:1316-1320` and the per-test entries `:448-461`, `:898`, `:923`; the batch list's G4a, G4b, G6b and G8 lines).

- **The acts match the sources.** Every DELETE row carries "nothing caught" (G8 ×5; G4a's six `ConsoleReadPathTest` DELETE-IF rows; G4b's IN_FLIGHT DELETE-IF) or the E the source names (#6, #7, #8 from G4a §5; #33, #34 from G4b §5). Every FOLD names the source's E: #20 the full loop (G4a: "they move into the first E"), #21 living loop, #22 SECOND_close, #23/#26 the full loop, #24/#28 the instruction witness, #38 THE_LOOP_CLOSES, #41/#42 the living loop.
- **The conditions match the sources' last column** (e.g. #6/#7 "G1, G3a, G5, G6"; #10-#15 "G6"; #16 "G1, G5, G6"; #20/#22 "+G4b"; #25/#29 none) and the batch list's G4b line ("CONDITIONAL on G1, G2, G3a, G3b, G4a, G5").
- **The removed set is exactly the table's 27.** `git diff 96a6c051 e163e359 | grep -E '^-\s+def test_|^-\s+it\('` prints 27 definitions (26 `def test_`, 1 vitest `it(`), and the same grep for `^\+` prints 0. The 27 names are the table's #1-8, #10-15, #20-24, #26, #28, #33, #34, #38, #41, #42, #45.
- **The totals re-add:** 12 + 5 + 10 = 27 removed; 8 + 1 + 1 + 4 + 1 + 1 + 1 + 1 = 18 left; 27 + 18 = 45 (5 + 27 + 13).
- **"Met" readings checked against the source ledgers.** For every removed test's name I searched the raw ledgers (G6a `4538/runs/*/record.json`, G6b `4539/ledger/*.json`, G1 `4540/ledger/*.json`, G2a `4541/ledger.json`, G2b `4542/*.jsonl`): 0 hits for all 26 Python names. In G3b's results (`4518/results/G3b-*/*.json`) five removed tests have a non-ok status, each only on a σ with E\* red: G3b-153 (E\* red: both loops), G3b-161 (E\* red: full loop and SECOND_close), G3b-285 (E\* red 44) — as the maker says. In G4a's ledger every σ this share leans on has the E\* reds the maker quotes (G4a-147: 6; G4a-149: 3; G4a-141, -081, -102, -099, -162, -169, -212: 1 each; G4a-140: 2; G4a-012: 6; G4a-174, -180, -182, -184: 0).
- **One batch-list "met" reading does not hold:** the G6b line ("G4a's DELETE-IF rows: met as far as G6b's σ reach (none reddened them)"). G6b's ledger `G6b-258-card_triage_signals_a_card_with_no_report_is_exc-VIEW.json` records `runs.test_console.red = [test_console.ConsoleReadPathTest.test_a_card_with_NO_REPORTS_is_a_phantom_in_NEITHER]` (appendix `dispositions-G6b-INV-4539.md:525`, `[3-] :: - || console×1`). The maker followed the ledger and left #16; nothing was deleted on the wrong reading. The other seven G4a DELETE-IF rows have no G6a or G6b hit, so for them the line holds.
- **Mismatches in the maker's own lines (records only; no act depends on them):** see A3 (#17's "E\* red 0" is G1's line-level argument, not a run), A4 (#42 is a FOLD whose three claims E already carried at the base), A5 (the stale-cite list misses one file) and A6 (the maker's own unnamed-red rule was not applied to G3a σ P7).

## 3 · Red-first, re-driven

**Fifteen rows**: every FOLD (#20, #21, #22, #23, #24, #26, #28, #38, #41, #42) and every DELETE that names an E (#6, #7, #8, #33, #34), under **16 σ in 32 runs**. For each σ there was one run at the base `96a6c051` (T and the named E), since T does not exist at the tip, and one on the maker's bytes `e163e359` (E alone).
- The G4a σ are the investigator's own diffs (`…/scratchpad/g4a/sigma/G4a-nnn.diff`). The G4b σ are the maker's reconstructions (`…/scratchpad/4556/redfirst/*.diff`), and one G4b σ (295) is my own reconstruction. `…/scratchpad/4540/diffs/` does not exist.
- My driver (`sigma.py`) does the following for each run:
  1. asserts a clean tree;
  2. applies the one σ and records its hunk count (1 in every run);
  3. runs `python3 -m unittest -v` with `SPINE_TEST_WORKER=4570`;
  4. restores with `git checkout --`;
  5. asserts the sha256 unchanged and `git status --porcelain` empty.
- Across all 58 runs of this review, `ledger.jsonl` shows every σ run one-hunk and restored: `any not one-hunk/not restored: []`, 57 σ runs and 1 clean run.

| row (act) | σ (source) | T's failing line at the base `96a6c051` | E's failing line at the base | E on the maker's bytes `e163e359` |
|---|---|---|---|---|
| #20 RESOLVED_task (FOLD → full loop) | G4a-141, `escalation_read.py` open-queue predicate `AND t.resolved_at IS NULL` dropped (the investigator's diff) | `test_console_escalations.py:348` `'esc-worked' unexpectedly found in {…}` (the closed task still on the read) | `test_full_loop_rehearsal.py:837` `'3c44…' unexpectedly found in [...]` ("the closed task is still on the live queue") — same property | red, `:856`, the same assertion (E's own, not the fold's) |
| #21 SUPPRESSED (FOLD → living loop) | G4a-212, `read_escalations` hard-codes `reason="unreached"` | `test_console_escalations.py:265` `'unreached' != 'endpoint_suppressed'` | `test_living_loop.py:822` `'unreached' != 'channel_failed'` — the same property (the reason the read carries), E's own member | red, `:833`, E's own `channel_failed` line |
| #22 RESOLVE_route (FOLD → SECOND_close) | G4a-012, `session.py::_witnessed` swaps handle and display name | `test_console_escalations.py:786` the act's answer names the display name, not the handle `dean-rivera` | `test_console_escalations.py:920` the 409 names the display name, not `dean-rivera` — same property (the witnessed operator's identity) | red, `:782`, **the folded line** (`first.json()["resolved_by"]`) |
| #23 DRAFT + #26 UNSIGNED (FOLD → full loop) | G4a-169, a draft given an approval block | `test_console_notices.py:246` and `:390`, ERROR `pydantic_core…ValidationError: 3 validation errors for Approval` | `test_full_loop_rehearsal.py:636`, the same ValidationError from the draft-stage notices read — crash-shaped on the same read, as G4a §4 reading 4 says | ERROR, `:637`, the same read (before the fold's lines) |
| #24 SIGNED + #28 NEVER_RE_RENDERS (FOLD → instruction) | G4a-162, `_words` never takes the signed branch | `test_console_notices.py:342` `'notice_columns' != 'signed_artifact'`; `:374` `0 != 1 : the read called render_body for a notice whose words were already signed` | `test_console_instruction.py:369` `'notice_columns' != 'signed_artifact'` — same property as #24; #28's T fails on the render count, E on the source word, one σ | red, `:387`, E's own source line |
| #38 ALL_FOUR (FOLD → THE_LOOP_CLOSES) | G4a-149, `_IN_FLIGHT` truncated to its first state | `test_console_holds.py:390` `Lists differ: [] != ['ef93…']` (the live notice not listed) | **green** (`test_THE_LOOP_CLOSES … ok`): pre-fold E does not catch it | red, `:733` `Lists differ: [] != ['bc13…']`, **the folded in-flight line** |
| #41 beat_carries_the_clock (FOLD → living loop) | R-302′ (the maker's reconstruction, `sweep_stale` returns `notice_task`) | `test_stale_clock.py:619` `'notice_tasks' not found in {'notice_task': 0, …}` | **green** (`… ok`): pre-fold E does not catch it | red, `:740`, **the folded line** |
| #42 routed_clock (FOLD → living loop) | R-243 (the maker's reconstruction, `_open` skips the staging insert) | `test_stale_clock.py:511` `0 != 1 : the second sweep re-sealed an open clock` | `test_living_loop.py:757` `ValueError: not enough values to unpack (expected 1, got 0)` — same property (the one `report.stale_escalated` seal) | ERROR, `:768`, E's own unpack |
| #42 (second σ) | R-245′ (the maker's reconstruction, `_open` answers 1 on a deduplicated conflict) | `test_stale_clock.py:506` `1 != 0 : the second sweep re-opened an open clock` | `test_living_loop.py:751` `1 != 0 : the second beat re-opened the routed clock` — same property | red, `:756`, E's own line |
| #6 channel_and_tier (DELETE, E full loop) | G4a-081, tier → `authenticated_member` | `test_api.py:77` `('member_web', 'authenticated_member') != ('member_web', 'unverified')` | `test_full_loop_rehearsal.py:580` `('authenticated_member', 'member_web') != ('unverified', 'member_web')` — same pair | red, `:581`, same |
| #6 (second σ) | G4a-102, channel → `member_sms` | `test_api.py:77` `('member_sms', 'unverified') != ('member_web', 'unverified')` | `:580` `('unverified', 'member_sms') != ('unverified', 'member_web')` | red, `:581`, same |
| #7 typed_report (DELETE, E deflection) | G4a-099, the redirect flag inverted | `test_api.py:174` `True is not false` | `test_api.py:357` `True is not false` — same property | red, `:327`, same |
| #8 HIGH_NEED_sorts (DELETE, E full + living) | G4a-140, `ORDER BY high_need DESC` dropped | `test_console_escalations.py:316` `['aaa-ordinary', 'zzz-highneed'] != ['zzz-highneed', 'aaa-ordinary']` | full loop `:811` and living loop `:818`, "the most-at-risk person is not what the seat meets first" — same property | red, full `:830`, living `:829` |
| #33 PENDING_APPROVAL (DELETE, E reject CAS) | R-293 (the maker's reconstruction of G4b-293: the approve pre-read admits only `state = 'draft'`) | `test_console_approve.py:278` `404 != 200` | `test_console_reject.py:528` `404 != 200` — same property | red, `:528`, same |
| #34 SERVED_or_DISCHARGED (DELETE, E two) | G4a-147, served audiences listed as holds | `test_console_holds.py:414` `Lists differ: [0, 1] != [1]` | `resolving_a_notice_ENDS_ITS_AUDIENCE_TOO` `:495` `([], [{'audience_idx': 0, 'status': 'served'}]) != ([], [])` — leg (b), same property; `TWO_OF_THE_FOUR` green on this σ (as the ledger says) | red, `:460`, same |
| #34, leg (a) | G4b-295 as G4b describes it ("holds read drops unserved"), **my reconstruction**: `console/holds.py:225` `… AND status = 'unserved' AND false` | `test_console_holds.py:414` `Lists differ: [] != [1]` | `TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY…` `:843` `0 != 1` (its `len(got["unserved"]) == 1`), the same property | red, `:825`, same |

**Result.** At the base, T went red on every σ. The named E went red on the same property on every σ except the two where the fold is the catch: #38 on G4a-149 and #41 on R-302′, where the pre-fold E is green. On the maker's bytes, E went red on every σ with T gone. **No deletion's E fails to redden on the same property under the same σ.** The #23/#26 pair is crash-shaped on both sides (the draft read raises), as G4a's §4 reading 4 records; the teeth below drive their claims without the crash.

**One probe of the "nothing caught" rows (mine, beyond the investigators' σ; it bears on A1).** I set `console/queue.py:380` to `LIMIT 0` (`cur.execute(_SQL, (key[0], *key, 0))`).
- `p-Q-base`: `Ran 55 tests in 18.234s` / `FAILED (failures=17, errors=8)`, the six deleted `ConsoleReadPathTest` rows among the reds.
- `p-Q-tip` (`test_console`, `test_console_ledger`, `test_session`): `Ran 76 tests in 54.241s` / `FAILED (failures=11, errors=6)`. The reds are 16 kept `test_console` tests and one `test_console_ledger` test; **none of the 12 named E\* in the run** is red.
- `p-Q-tip-journeys` (`test_journey_1_member_reports`, `test_console_route_guard`): `Ran 8 tests` / `FAILED (failures=1)`, with journey 1 red at `:495`. The clean control gives `Ran 8 tests` / `OK`.

## 4 · The folds' teeth — for each moved assertion, a σ of my own

Each row below is a σ that is not the maker's (and not the investigator's). For each I ran T and the pre-fold E at the base, and the post-fold E on `e163e359`. All runs were one hunk and restored.

| moved assertion (fold) | my σ (one hunk, not the maker's) | T at the base, and the pre-fold E | the post-fold E on `e163e359` |
|---|---|---|---|
| #20: the task row keeps `resolved_at`, `resolved_by` and the typed reason (full loop ⑧) | `notify/restore_reach.py:858`: the CAS writes `reason.strip()[:7]`, a truncated account | T red `test_console_escalations.py:355` `'front desk' not found in 'reached'`; pre-fold full loop **ok** | red `test_full_loop_rehearsal.py:876` `'knocked on the door' not found in 'knocked' : the person came off the queue and the row forgot the walk…` (**the folded line**) |
| #21: the STOP member is owed with `endpoint_suppressed` (living loop) | `notify/restore_reach.py:566`: `reason = "endpoint_suppressed"` → `"unreached_timeout"` (the opener, not G4a-212's read) | T red `:265` `'unreached_timeout' != 'endpoint_suppressed'`; pre-fold living loop **ok** | red `test_living_loop.py:839`, the same message (**folded line**) |
| #22: the seal keeps `opened_reason` (SECOND_close) | `restore_reach.py:912`: staged `"opened_reason": None` | T red `:807` `None != 'unreached_timeout'`; pre-fold E **ok** | red `test_console_escalations.py:810` `None != 'unreached_timeout' : the seal lost WHY the task opened` (**folded line**) |
| #22: the act's answer names the session operator | `restore_reach.py:922`: the returned `resolved_by` is `member_ref` | T red `:786` `'esc-closed-by-a-name' != 'dean-rivera'`; pre-fold E **ok** | red `:782` `'esc-resolve-twice' != 'dean-rivera'` (**folded line**) |
| #23: a draft's read names no approver (full loop ④) | `console/notice_read.py:421`: `approval = None` → a fabricated `Approval(owner_ref, "drafted", now)`, which does not crash, unlike G4a-169 | T red `test_console_notices.py:247` `Approval(…) is not None : a draft carried an approver`; pre-fold full loop **ok** | red `test_full_loop_rehearsal.py:647`, the same message (**folded line**) |
| #26: an unsigned read's source is `notice_columns` | `notice_read.py:349`: the unsigned branch says `source="signed_artifact"` | T red `:392` `'signed_artifact' != 'notice_columns'`; pre-fold **ok** | red `:650` (**folded line**) |
| #26: the unsigned body is the guarded reader's render | `notice_read.py:351`: body `render_body(…) + " "` | T red `:397` (the body carries a trailing space); pre-fold **ok** | red `:654` (**folded line**) |
| #24: the signed body is the artifact's `rendered_body` byte for byte | `notice_read.py:337`: `signed_words(…) + "\n"` | T red `test_console_notices.py:346` (a trailing `\n`); pre-fold instruction E **ok** | red `test_console_instruction.py:400` (**folded line**) |
| #28: a signed notice is never re-rendered | `notice_read.py:337`: the signed branch calls `render_body` once (`… if render_body(…) else None`) | T red `:374` `0 != 1 : the read called render_body…`; pre-fold **ok** | red `:390` `0 != 1 : the read re-rendered a notice whose words were already signed` (**folded line**) |
| #38: the overlay is in `live_overlays` (THE_LOOP_CLOSES' held read) | `console/holds.py:86`: `_LIVE_OVERLAYS = sorted(…)[1:]` (the overlay set, not G4a-149's in-flight set) | T red `test_console_holds.py:385` `'contact_attempted' not found in ['engaged']`; pre-fold **ok** | red `:728`, the same (**folded line**) |
| #41: the beat's clock report carries `notice_tasks` (living loop) | `worker.py:1592`: the stale organ reports only `routed_tasks` (the beat's side, not R-302′'s `sweep_stale` return) | T red `test_stale_clock.py:619` `'notice_tasks' not found in {'routed_tasks': 0}`; pre-fold **ok** | red `test_living_loop.py:740` `… {'routed_tasks': 1}` (**folded line**) |
| #42: one routed task after beat 2 (`test_living_loop.py:762-763`) | **none constructible.** A second open task of the kind is forbidden by 0115's partial unique index, and a resolved one has no writer except the named-human `resolve_stale_task`. Every one-hunk σ I tried in `_open` reddens `:693` or `:756` first. | — | E already asserted the same thing at the base, after every beat: `test_living_loop.py:1215-1216` (`_routed_tasks(card) == [True]` and one sealed `report.stale_escalated`), `:1235-1237` at the tip. See A4. |

**Result.** 11 σ of mine over the ten folds. For the nine folds other than #42, every moved assertion is driven by one of them:
- T red at the base on every σ;
- **the pre-fold E green on every σ**, which is the gap the fold closes;
- **the post-fold E red at the folded line on every σ**.

The folds have teeth. The one exception is #42: its line cannot be reached by one hunk, and E already held its claim (A4).

## 5 · LEFT rows checked

Seven LEFT rows spot-checked for the stated reason; each holds:
- **#43 paging j**: the ledger is cited. `exchange/CAPABILITY_LEDGER.md:243`, row I-10, has the witness `tests/test_paging.py::PageLane::test_j_the_beat_carries_the_page_organ`. `packages/spine/tests/test_capability_ledger.py`'s header check 3 reads "a `witness` names a test module that does not exist, or a class or test …".
- **#44 UNCONFIGURED**: the records are cited. `crucible/BOOK_V_THE_GAP_LIST.md:727` and `packages/spine/escalation.py:108` both name the test as the witness that organ 6's calendar seam reports `unconfigured`.
- **#40 OVERFLOWED**: the founder mark is present. `test_console_quarantine.py:1228` carries the founder's `⚑ HIS` mark, inside the test whose `def` is at `:1212`. I cite it by line and do not restate it.
- **#16 phantom**: the ledger is cited. G6b σ 258's raw record names T as the one red in `test_console`, with the E\*-core flag `-`.
- **#29 members_notice_page**: the fixture routing is as claimed. T (`test_health_seam.py:628-632`) asserts that `spa-shell-fixture` is absent from `/n/<token>`. It rests on the class fixture, which writes a fixture `index.html` into a temp dist and mounts it (`setUpClass`, `:110-116`). G4a §5 (`:1494`) says the named E\* run with no mount, so the fold needs that machinery inside a lifecycle or notice-page E.
- **#31 skew**: the fixed-`now` boundary is as claimed. `test_oidc_expiry.py:88-90` admits `1699999940` and `1699999940.25` and refuses `1699999939.75`, a quarter-second boundary that a route-level E crossing on the wall clock cannot hold without patching time.
- **#32 operators_words**: no host is named. G4a §5 (`:1499`) says "the batch names the host", and the batch list's G4a line names none.

## 6 · The concerns judged

**(1) The eight KEEPs from the machine ledgers.** Verified five of the eight against the ledger rows the maker cites (three asked):
- *WHITESPACE (#17), G1-004:* `4540/ledger/G1-004-intake_report-a-blankref.json` — `red: [test_human_act_actor.HumanActActor.test_a_WHITESPACE_reporter_ref_lands_as_ANONYMOUS_and_SEALS]`, `estar_red: []`, **`estar_checked: false`**, phases `A1` (3 modules) and `C` (test_human_act_actor). The appendix row (`dispositions-G1-INV-4540.md:676`, `1/0 | 0`) reports E\* red 0 by G1's stated line-level rule (E\* modules outside the run set are "green by construction", `:22`), not by an E\* run. Holds as a KEEP; see A3 for the wording.
- *HIGH_NEED_person (#19), G3b-145 and G3b-163:* `4518/results/G3b-145-derive_unreached-a/` and `…G3b-163-_REACHED-c/` — in each, `p2_test_console_escalations.log` reads `Ran 20 tests … FAILED (failures=1)` with the one FAIL `test_a_HIGH_NEED_person_APPEARS_flagged_and_a_REACHED_one_does_NOT`, while `p2_test_full_loop_rehearsal.log` reads `Ran 1 test … OK` and `p2_test_living_loop.log` `Ran 19 tests … OK`. Holds.
- *phantom (#16), G6b σ 258:* `4539/ledger/G6b-258-…-VIEW.json` — `runs.test_console.red = [test_console.ConsoleReadPathTest.test_a_card_with_NO_REPORTS_is_a_phantom_in_NEITHER]`, `test_migrations` and `test_pipeline` OK; appendix `:525` flag `[3-]` (E\*-core not run). Holds as "not established that any E catches it".
- *ANSWER and LIFT (#36, #37), G6b σ 141:* `4539/ledger/G6b-141-…-TRIGGER.json` — `test_console_freeze` red on `…ANSWER_IS_THE_POSTURE_READ…`, `…LIFT_is_a_NEW_EPISODE…` and two non-E\* siblings; none of that module's five E\* (the 172-list) is red; flag `[6-]`. Holds.
- *emergency_text (#18), G1-091:* `estar_checked: true`, B1 ran both loops, B2 `test_api` and `test_console_quarantine`, `estar_red: []`; `not_run` includes `test_walk_join`. Holds, as the maker words it.
- *Whose rule.* KEEP when "some σ reddens T and no E reddens on it" is the doctrine's own table (`exchange/TESTING_DOCTRINE.md` §3 row 1), and step 6 ("nothing is deleted on opinion") means a deletion needs E's red as evidence. Reading the test's name from the ledger the report was printed from is re-reading the report's own evidence, not a new reading. The maker's is the reach: its brief said to search the report's appendix, and for #36/#37 it went past both the brief and the batch list, which do not name G6 as a condition of G4b's rows. The reach can only leave tests in place, so it cannot weaken a check. Two of the eight (CAMPUS_LIFT G4a-174, DESTROYED G4a-180/-182/-184) are KEEP in G4a's own report text (`dispositions-G4a-INV-4543.md:1449`, `:1453`: "turns it into KEEP"), not by the maker's search.

**(2) σ 258 against the batch list's G6b line.** G6b's ledger is right and the line is wrong for one row (the table section above gives the record). The line holds for the other seven G4a DELETE-IF rows.

**(3) The three deletions its own checks refused — right, each.**
- *paging j (#43):* `exchange/CAPABILITY_LEDGER.md:243` (row I-10) names `tests/test_paging.py::PageLane::test_j_the_beat_carries_the_page_organ` as its witness, and `test_capability_ledger.py`'s header check 3 refuses a witness that does not exist. Deleting it turns the oracle red unless the ledger row is re-pointed in the same landing, and the maker's brief bars that edit. Right.
- *UNCONFIGURED (#44):* `crucible/BOOK_V_THE_GAP_LIST.md:727` and `packages/spine/escalation.py:108` both cite it by name as the witness that organ 6's calendar seam reports `unconfigured` on every campus. It is not on the inventory's §7c gap-pin list (`testing-inventory-INV-4507.md:745`, "not claimed complete"). Calling it a gap pin is the maker's reading. Deleting it would leave a product-code comment naming a witness that does not exist, and the unit was test-files-only. Right to leave it; whether it is a gap pin is for the hand.
- *OVERFLOWED (#40):* `test_console_quarantine.py:1228` (inside the test starting at `:1212`) carries `**⚑ HIS:**`. THE_HANDOFF §2.2 ("A line carrying ⌁ or ⚑ stays byte-identical") and §4.7's records check 5 ("no `-` line carries ⌁ or ⚑") both forbid removing it. Right. `git diff 96a6c051 e163e359 | grep -c '^-.*[⚑⌁]'` → `0`.

**(4) The seven fold runs where E was already red at an earlier assertion.** Each moved assertion was driven by a σ of my own that reaches it (the teeth table). Every one turned the post-fold E red **at the folded line**, and under every one the pre-fold E stayed green, with T red at the base. #42 is the exception: no σ reaches its line, because E already asserted the same thing at the base (A4). ALL_FOUR and beat_carries_the_clock: the pre-fold E stays green under the maker's σ (`rf-f38-base`: `test_THE_LOOP_CLOSES … ok`; `rf-f41-base`: `test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS … ok`), and the post-fold E goes red at the fold (`:733`, `:740`).

**(5) The G4b reconstructions against G4b's descriptions** (`dispositions-G4b-INV-4519.md:85`, `:898`, `:923`, `:460`):
- *R-243*, `_open`'s staging insert under `if False:`, matches "G4b-243 _open no-seal". Both T and E go red on the seal (see the red-first table).
- *R-293*, the approve pre-read `AND state = 'draft'`, matches "G4b-293 approve pre-read draft only".
- *R-245′*, `_open` returns 1 on a conflict, is **not** G4b's "G4b-245 _open no-dedupe / dedupe removed". The prime says so, and the report says so. It is a sibling σ on the same dedupe. G4b's own reading would more likely drop the `ON CONFLICT … DO NOTHING` guard, which raises on the second insert. Both redden T and E, so the disposition does not turn on it.
- *R-302′*, `sweep_stale` returns `notice_task`, is **not** G4b's "G4b-302 sweep return keys". G4b records living loop red on G4b-302, but the pre-fold living loop is green on R-302′ (`rf-f41-base`). So G4b-302 changed some other key, and R-302′ was chosen to reach the fold, which the report discloses.
- I reconstructed G4b-295 ("holds read drops unserved") myself as `rf-d34b`, for #34's leg (a).

**(6) The vitest deletion (V044).** `npx vitest run` under `web/` (after `npm --prefix web ci` from the tracked lock, exit 0): base `96a6c051` → `Test Files  10 passed (10)` / `Tests  281 passed (281)`, exit 0; tip `e163e359` → `Test Files  10 passed (10)` / `Tests  280 passed (280)`, exit 0. That is the maker's 281 → 280. The case's two legs are still witnessed at the tip. The pending leg: `CaseRoom.test.tsx:759` asserts `.theact:not(.refuseact) .signhold` on `pending()`. The draft leg: `:774`, on `pending({ state: 'draft' })`. That matches G8 §6 (`dispositions-G8-INV-4521.md:618`).

**(7) The oidc signer control (#9) is not one of PR-17's named controls.** Doctrine §8.6 and its 03:06 correction name the controls PR-17 applies to: "**eight** §7c-2 can-it-fail controls (P18, P19, P36, P47, P48, P49, P53 and W-1b's scanner control) … and … G7's fourteen controls by its §4 list". `test_oidc_expiry.ExpiryValidation.test_finite_future_expiry_is_accepted` is G4a's, and G4a's own PR-17 control is `test_console_route_guard::…test_the_WALK_IS_NOT_VACUOUS` (`dispositions-G4a-INV-4543.md:311`, `:803`). G4a disposes of #9 as **DELETE** (`:1498`), and its §4 reading 5 (`:1419`) leaves "whether an independently-signed witness has a value the doctrine's table does not see" as "a reading for the orchestrator". So the KEEP rests on the batch list's G4a line alone ("the oidc signer control KEEP (PR-17)"). The maker's brief makes that line binding, and a KEEP weakens nothing. See A2.

**(8) The merge overlap.** This share's hunks, by base line, in `test_full_loop_rehearsal.py` are insertions after 186, 638 and 845; in `test_living_loop.py`, after 735, 752 and 823. The siblings, from `git diff -U0 96a6c051 origin/claude/<branch>`: 4557 inserts in the full loop after 549 and 615; 4555 inserts in the full loop after 176, 196 and 604; 4554 inserts in the full loop after 675 and in the living loop after 888, 898 and 914. 4557 also shares `test_console_holds.py`: its `-U0` hunk replaces 890-891, while this share removes 371-392 and 404-416 and inserts after 752. **Every position is distinct.** The nearest pairs are 10 lines apart (186 against 176 and 196) and 23 apart (638 against 615). Beyond the brief's letter, I also ran `git cherry-pick -n beadafd0 2b96f669 135e65bc e163e359` onto `96a6c051` in my worktree. It exited 0, with 47 files changed, 416 insertions and 2,447 deletions. The three co-edited E tests (the full loop, `ONE_INCIDENT_IS_CARRIED…` and `THE_LOOP_CLOSES`) ran `Ran 3 tests in 55.179s` / `OK` on the four shares together. `git apply -R --check` of this share's own diff on that combination exited 0, so the revert applies there too. The tree was then reset to the tip, with `porcelain-lines 0`.

**(9) The maker's §Open concerns.**
1. G6b against the batch list (#16): the maker is right; see (2).
2. G6 is not a named condition for G4b, and E\*-core was not run on σ 141 and σ 258. Both are true: the ledger flags are `[6-]` and `[3-]`. The KEEPs are the conservative direction; see A7.
3. The report-only groups are silent by loss. True: `4517/` is absent, and G4b and G5 carry "(in the lost scratch; not re-derived)". I did not re-run their σ sets (Could not verify). One place where the maker's own rule was not applied: G3a's σ P7 reads "4/0 (`test_console_holds` 1, `test_lifecycle` 3)". That names T's module with an unnamed red for #34 and #38. Their C(T) holds no G3a function (G4b's per-test entries, `dispositions-G4b-INV-4519.md:449`, `:459`: "other groups' functions in the body: G4a×19, G5×2"), so P7 cannot reach them and "met" stands (A6).
4. #40, #43 and #44 can leave only by a founder or orchestrator act. Right, per (3).
5. Stale cites in dated records. True, and they are append-only history. The list misses `evidence/doors/journey2-2026-09-24/DOOR-4426.md`, which cites `test_the_routed_clock_is_IDEMPOTENT_across_beats` (A5). No product file and no checker cites a removed test: the only live-code citations of removed names are the fold comments in the E modules. The capability ledger names none, and `test_capability_ledger`'s check 3 is therefore not engaged.
6. Parallel batches: see (8).
7. P58: the sentence "it cannot prove the line RENDERS" stays in `test_member_surface_floor.py:26`. Only its pin is gone, as §8.6 rules.

## 7 · The suite after

`suite.sh` ran every touched Python module **in one process** per ref, in the order of `evals/statespec_shards.py`'s partition at n=6. `discover`, `partition` and `check_complete` were imported; `main` was not run. Worker `4570`. Both refs printed `modules=129 sizes=[22, 22, 22, 21, 21, 21] check_complete=[]`. Base `96a6c051` ran 18:45:54Z–18:49:54Z (`ALL OK`, exit 0); tip `e163e359` ran 18:49:54Z–18:53:48Z (`ALL OK`, exit 0).

| module | shard·position, base → tip | mine, base → tip | the maker's, before → after | equal |
|---|---|---|---|---|
| `test_console_lexicon` | 1·6 → 1·6 | Ran 19 → Ran 17 | 19 → 17 | yes |
| `test_member_surface_floor` | 1·12 → 1·12 | Ran 5 → Ran 4 | 5 → 4 | yes |
| `test_api` | 2·2 → 2·2 | Ran 23 → Ran 21 | 23 → 21 | yes |
| `test_console_escalations` | 2·5 → 2·5 | Ran 20 → Ran 16 | 20 → 16 | yes |
| `test_console_notices` | 2·6 → 2·6 | Ran 16 → Ran 12 | 16 → 12 | yes |
| `test_console_panel_sentences` | 3·6 → 3·6 | Ran 16 → Ran 15 | 16 → 15 | yes |
| `test_stale_clock` | 3·19 → 3·19 | Ran 23 → Ran 21 | 23 → 21 | yes |
| `test_console` | 4·1 → 5·1 | Ran 55 → Ran 49 | 55 → 49 | yes |
| `test_console_holds` | 4·5 → 4·5 | Ran 27 → Ran 25 | 27 → 25 | yes |
| `test_console_approve` | 5·4 → 5·4 | Ran 12 → Ran 11 | 12 → 11 | yes |
| `test_console_instruction` | 5·5 → 5·5 | Ran 12 → Ran 12 | 12 → 12 | yes |
| `test_full_loop_rehearsal` | 5·9 → 5·9 | Ran 1 → Ran 1 | 1 → 1 | yes |
| `test_verification` | 5·21 → 5·21 | Ran 20 → Ran 19 | 20 → 19 | yes |
| `test_living_loop` | 6·11 → 6·11 | Ran 20 → Ran 20 | 20 → 20 | yes |

The sums, by the same script over `suite.out`: **269 → 243**, a drop of **26** = the 26 Python tests removed. Every module was `OK` at both refs. The shard move of `test_console` is A10. **Vitest**: base `Test Files  10 passed (10)` / `Tests  281 passed (281)`; tip `Tests  280 passed (280)`; both exit 0.

**Nothing left running.** `docker ps -a --filter name=spine-intake-test-pg-4570 -q | wc -l` → `0`. `pgrep` for my worker finds nothing. The worktree was removed with `git worktree remove` (exit 0), and `git worktree list | grep -c door-4570` → `0`.

## 8 · The walls

- `python3 evals/check_landing.py --base origin/main --head HEAD`, run in my worktree at `e163e359` with `origin/main` = `96a6c051`: **exit 0**.
  ```
  check_landing: base origin/main  head HEAD  1 commit(s)  15 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  • trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 157 added line(s) in 8 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
  check_landing: ✓ all five checks clean
  ```
- **Fictional data only.** The added lines contain no email, phone or URL shape: `git diff 96a6c051 e163e359 | grep -E '^\+[^+]' | grep -nE '@|[0-9]{3}[-. ][0-9]{4}|https?://'` prints nothing over 153 non-empty added lines. The fixtures they touch are the tests' own fictional seats (`dean-rivera`, `seat-rehearsal-desk`). No ⚑ or ⌁ line is removed (`grep -c '^-.*[⚑⌁]'` → `0`).
- **My own conduct.** I opened nothing under `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`, and no `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault. Every repository-wide `git grep` carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*'`. The others were confined to `packages/spine`, `db/migrations` or a named file. None printed a walled path. Product log lines in my run logs name missing key *names* ("missing FIREWORKS_API_KEY"); no value appears. I did not write to `main` or to the branch, did not push, and ran no freeze, stamp, `land.sh`, `boot.sh` or full oracle. I touched no other worker's container (4565, 4566, 732, 1019 and 9404 were up and were left alone). I spawned no agents.

## 9 · The register entry

The maker's report proposes **no** `exchange/CHECKER_CHANGES.md` entry text (its "Proposed ledger rows: none are needed" is about the capability ledger). What it gives is true to the bytes:
- **27 removed** = 17 deleted (12 "nothing caught" + 5 naming E) + 10 folded;
- 26 Python + 1 vitest (the diff's 27 removed definitions, 0 added);
- 18 left;
- `15 files changed, 157 insertions(+), 678 deletions(-)`;
- the Python drop of 26 re-derived in §7;
- vitest 281 → 280.

**The revert** `git revert e163e359f45d0aa27484d92a0f822b8fed6c3bb4` restores the base tree exactly, since the commit is the only one on `96a6c051`. The reverse patch also applies on the four shares combined (§6 (8)). The entry the hand writes should carry A1's qualification for #10-#15, and may record #42 as a DELETE naming the living loop (A4).

## BLOCKING

**None.** Every deletion's named E went red on the same property under the group's σ; for the "nothing caught" rows, see A1. Every fold's moved assertion was shown to bite under a σ of my own, and the post-fold E went red at the folded line. The touched modules are green at the tip with the expected counts. The walls hold. The one finding about what the batch deletes, A1, is advisory under this brief's rule: "only behaviour or security findings block". The σ it rests on is still refused, at the tip, by seventeen kept tests.

## Advisory

- **A1. "Nothing caught" is not true of the six `ConsoleReadPathTest` deletions (#10-#15) under the doctrine's own definition. The hand should decide their basis before the combined landing.**
  - The probe was mine, beyond the investigators' σ sets. I changed `packages/spine/console/queue.py:380` to `cur.execute(_SQL, (key[0], *key, 0))`: the queue silently returns nothing (a class-c wrong constant in `read_queue`, the G4a function all six call).
  - At the base, `p-Q-base` gave `Ran 55 tests … FAILED (failures=17, errors=8)`. All six deleted tests are among the reds, and so is `test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards`, whose own docstring calls it "The anti-inertness witness … a queue that silently returned nothing would make every assertion above vacuously true" (base `test_console.py:2154-2158`).
  - At the tip, `p-Q-tip` ran `test_console` and the two E\* modules whose tests reach `read_queue`, `test_console_ledger` and `test_session`. The only product caller is `GET /api/console/queue` (`api/app.py:505`), and the test callers are those three plus `test_journey_1_member_reports`, `test_console_route_guard` and `test_pipeline`. Result: `Ran 76 tests … FAILED (failures=11, errors=6)`, **0 of the 12 named E\* in the run red**. The reds are 16 kept `test_console` tests and `test_console_ledger.…test_the_LEDGER_REFUSES_without_a_session_and_NAMES_NOBODY` (`:664`, not E\*).
  - `p-Q-tip-journeys` gave `test_journey_1_member_reports.JourneyOne.test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG` red at `:495`, and green on the clean tip (`clean-tip-journeys`, `OK`). That journey is not yet in E\*: §8.8, on the evidence branch, says the journeys "qualify by the same letter … and are admitted by their own dated append once all five are on main".
  - So by §1 (S1 and S2 against the named 172, or the 195 of §8.8) each of the six has signal, and §3 row 1 reads KEEP. G4a's "nothing caught (on G4a's σ)" (`dispositions-G4a-INV-4543.md:1476-1482`, the six plus the kept phantom) holds only over the 13 σ it ran on the module. None of G4a's σ over `read_queue` and its helpers empties the page (`g4a/ledger.jsonl` G4a-185…198 and 207…210).
  - No detection is lost for this σ, because kept tests refuse it, and journey 1 will once admitted. That is why this is not blocking.
  - The lawful basis is one of three:
    - (i) journey 1's admission to E\*, after which the six are DELETE naming it for this σ;
    - (ii) a reading by the hand that a σ refused by kept non-E\* tests confers no signal, which the doctrine does not say today;
    - (iii) restore the six.
  - The register entry must not record these six as "nothing caught" measured without this qualification.
  - The same question may apply to the other shares' "nothing caught" rows. I did not look.
- **A2. The oidc signer control (#9) is KEEP on the batch list's reading, not on PR-17's named list.** Doctrine §8.6 names G8's eight and G7's fourteen controls. G4a names its own PR-17 control elsewhere and left #9 as DELETE, with the signer question "a reading for the orchestrator". If the hand means PR-17 to reach it, a dated append naming it closes the gap. It is a leave, so nothing is weakened.
- **A3. Two "E\* green" sentences say more than their ledgers measured.**
  - The maker's #17 line reads "G1-004 reddened it with E\* red 0", and the commit body reads "A row where another group's sigma reddened the test with every E\* green was left".
  - G1-004's record has `"estar_checked": false`: its zero is G1's line-level argument (`dispositions-G1-INV-4540.md:22`), not a run. G6b σ 141 and σ 258 have E\*-core flag `-` (not run).
  - The KEEPs stand, because a deletion needs E's red and none is measured. The sentences should say "no E\* measured red", in the ledgers' own terms (§3.17).
- **A4. The #42 fold adds nothing E lacked, and the maker's disclosure misplaces the third claim.**
  - The base E already asserted, after every beat, `self.assertEqual(self._routed_tasks(card), [True])` and a single sealed `report.stale_escalated` (`test_living_loop.py:1215-1216` at `96a6c051`; `:1235-1237` at the tip). Its "second beat routed_tasks 0" was at `:751`.
  - The folded line at `:762-763` is an earlier duplicate. No one-hunk σ reaches it without first reddening `:693` or `:756` (0115's one-open-per-kind index; no beat writer of `resolved_at`).
  - The maker says the fold adds the third claim, "no duplicate task". E held it at the base. So #42 is in substance a DELETE naming the living loop.
  - Harmless as landed. The register may name it either way.
- **A5. The stale-cite list (maker's concern 5) misses one file:** `evidence/doors/journey2-2026-09-24/DOOR-4426.md` cites `test_the_routed_clock_is_IDEMPOTENT_across_beats`. It is append-only history, so it is only a note.
- **A6. The maker's method was not applied uniformly.** Its rule ("a report speaks about T when it names … T's module or class with reds left unnamed") made #30 "not established". It was not applied to G3a σ P7 ("`test_console_holds` 1", E\* 0) for #34 and #38. By C(T) the answer is unchanged, since neither test's body runs G3a code (`dispositions-G4b-INV-4519.md:449`, `:459`), but the re-derivation lines should say so.
- **A7. Two of the eight KEEPs rest on σ whose E\*-core was never run**: #16 on G6b σ 258, and #36/#37 on σ 141, which the batch list does not name as a condition. Running E\*-core on those two σ would settle whether a later batch may take them. Until then the maker's leave is the doctrine's conservative reading.
- **A8. The batch list's G6b line should be corrected in the record.** "none reddened them" is false for `…phantom_in_NEITHER` (σ 258). Maker 4554 found the same line contradicted twice elsewhere.
- **A9. No register entry was proposed.** The report has only the revert line and the totals, so the hand writes the `exchange/CHECKER_CHANGES.md` entry. The figures it should copy are verified (§9).
- **A10. The six-way partition moved two modules.** `statespec_shards.partition` deals HEAVY modules by byte size, and `test_console` lost 231 lines. At the tip it moves from shard 4, position 1, to shard 5, position 1, and `test_damper` moves from shard 5 to shard 4 (`part.py`, `discover`/`partition`/`check_complete` by import).
  - Module count 129, sizes `[22, 22, 22, 21, 21, 21]` and `check_complete=[]` are the same before and after.
  - No check is lost. Doctrine §6's per-shard runtime, measured after each batch, will see the swap.

## Could not verify

- **The report-only groups' σ.** G3a's ledger (`4517/`) is absent. G4b's and G5's are re-emitted or re-typed ("in the lost scratch; not re-derived"). Every "met" on G3a, G4b or G5 rests on report text and the batch list's reading that silence means met. I re-derived none of their σ sets. In particular, G5 σ 120 and σ 155 over `worker.py` (`dispositions-G5-INV-4520.md:896`, `:931`) record "caught; counts … not re-derived", and I did not run them.
- **Targeted σ for each deleted `ConsoleReadPathTest` property.** These are the `console.queue` view's clauses in migrations 0024-0038, in G6a's half. G6a's run records name none of the six. I ran only the one gross σ of A1.
- **E\*-core on G6b σ 141 and σ 258**: not run by me or by G6b.
- **CI's interpreter.** Every run here is `python3` 3.14.3 locally. CI pins 3.12 (THE_HANDOFF §3.13). The full oracle and the combined landing's gate were not run (the never-line).
- **Journey 1's admission to E\*** is announced in §8.8, on the evidence branch, and has not happened. A1's option (i) waits on it.
- **The maker's token and tool counts** are its own approximations; I did not re-measure them.

## Cost

- **Tokens:** about 0.49 M by the context counter, which read 15,000,000 at the start and 14,510,793 at 18:57Z, before this report was written. It is an approximation from the counter, not a metered figure.
- **Tool uses:** about 215, counted from my transcript. Approximate.
- **Agents spawned:** 0.
- **Wall time:** 2026-09-25T18:03:32Z (the first command) to about 18:58Z (the report written).
- **Local compute:** 58 σ and control runs (`runs/ledger.jsonl`), two suite passes of 4.0 and 3.9 minutes (`suite.out`), one run of the four shares together (`Ran 3 tests in 55.179s`), and two vitest runs (`Duration 29.69s` at the base, `30.03s` at the tip).
- **Not delegated:** everything. The brief bars sub-agents.

SAFE
