*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4556 — the deletion batch, console share (G4a, G4b, G8)

*Maker 4556 (Opus 5.5). I built one unit on my own branch, committed it and pushed it. I spawned no agents. I did not land, merge, open a pull request or touch main. My scratch evidence is under `…/546409d0-…/scratchpad/4556/`, which is volatile.*

## The tip, the branch, what was pushed

- **Tip built on:** `origin/main` = **`96a6c05129f70a03cc4f224ec58ea096cd113305`**. I ran `git fetch origin` and then `git rev-parse origin/main`, starting at 2026-09-25T17:02:49Z.
- **Worktree:** `~/Work/.libration-platform-worktrees/batch-console-4556`, on branch `claude/batch-console-4556`. It was created with the brief's own `worktree add -b … origin/main`.
- **Pushed:** `claude/batch-console-4556` = **`e163e359f45d0aa27484d92a0f822b8fed6c3bb4`**. The local HEAD and the fetched `origin/claude/batch-console-4556` are the same sha.
- `git log --oneline origin/main..HEAD` gives one line: `e163e359 test: the deletion batch, console share — G4a, G4b, G8 (ruling 99; maker 4556)`
- **Revert:** `git revert e163e359f45d0aa27484d92a0f822b8fed6c3bb4`. It restores every deleted test and removes every fold. No product file changed, so nothing else has to move.
- **Worker and container:** I ran with `SPINE_TEST_WORKER=4556`, container `spine-intake-test-pg-4556`. `db_util` removes it after every module. `docker ps -a --filter name=spine-intake-test-pg-4556` printed nothing after the last run. I touched no other worker's container.
- **One slip to disclose:** my first deletion command put the helper call in a zsh variable (`$P`). zsh does not word-split that, so every line failed with "no such file or directory" and nothing changed. I re-ran the same calls written out in full.

## Totals

Definitions: a *row* is one test the batch list gives my share. *Deleted* means the test was removed with nothing moved. *Folded* means its named assertion moved into E first and then the test was removed. *Left* means I did not touch it; each reason is in the table.

| | G8 | G4a | G4b | all |
|---|---:|---:|---:|---:|
| rows in my share | 5 | 27 | 13 | **45** |
| deleted, "nothing caught" (ruling 110) | 5 | 6 | 1 | **12** |
| deleted, E named | 0 | 3 | 2 | **5** |
| folded | 0 | 7 | 3 | **10** |
| strengthened | 0 | 0 | 0 | **0** |
| left: re-derivation said KEEP (another group's σ reddened T with every E\* green) | 0 | 4 | 4 | **8** |
| left: re-derivation could not establish the condition | 0 | 1 | 0 | **1** |
| left: the hand's reading (the oidc signer control, PR-17) | 0 | 1 | 0 | **1** |
| left: E cannot carry the assertion without changing its story | 0 | 4 | 0 | **4** |
| left: the report names no host E | 0 | 1 | 0 | **1** |
| left: a founder mark ⚑ in the test's body | 0 | 0 | 1 | **1** |
| left: a capability-ledger witness I may not re-point | 0 | 0 | 1 | **1** |
| left: a gap pin cited by name, with no E to move it into | 0 | 0 | 1 | **1** |

The sums check: 12 + 5 + 10 = **27 tests removed**. That is 26 Python and 1 vitest. 8 + 1 + 1 + 4 + 1 + 1 + 1 + 1 = **18 left**. 27 + 18 = 45.

The Python count is also measured: 26 = the sum of the per-module drops in §Evidence (2+6+4+4+1+2+2+1+2+1+1).

## The table — every row

Source lines: **G4a §5** is `dispositions-G4a-INV-4543.md`, its §5 table (lines 1465–1500 of the file). **G4b §5** is `dispositions-G4b-INV-4519.md` §5 (lines 1324–1340). **G4b §4** is the same file's DELETE-IF list (lines 1265–1322). **G8 §6** is `dispositions-G8-INV-4521.md` §6 (lines 612–634). **BL** is `batch-list.md`. The re-derivations are the next section.

| # | test (full name) | act | E (or "nothing caught") | source | re-derivation |
|---|---|---|---|---|---|
| 1 | vitest `CaseRoom › §5.6 — only a DRAFT is offered a signature › shows the act on a draft and on a re-touched pending_approval` (V044) | deleted | nothing caught | G8 §6 row V044; BL G8 | firm |
| 2 | `test_console_lexicon.TheLexiconIsTotal.test_the_DELIBERATELY_RAW_set_is_PINNED_to_these_three` (P22) | deleted | nothing caught | G8 §6 P22; BL | firm |
| 3 | `test_console_lexicon.TheLexiconIsTotal.test_the_RULED_RAW_set_is_PINNED_to_these_two` (P24) | deleted | nothing caught | G8 §6 P24; BL | firm |
| 4 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_every_UNRULED_SURFACE_carries_its_REASON` (P50) | deleted | nothing caught | G8 §6 P50; BL | firm |
| 5 | `test_member_surface_floor.MemberSurfaceFloorTest.test_this_guard_DISCLOSES_its_own_limit` (P58) | deleted | nothing caught | G8 §6 P58; BL; doctrine §8.6 | firm |
| 6 | `test_api.ApiSliceTest.test_channel_and_tier_are_server_derived` | deleted | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | G4a §5 | met (G1, G3a, G5, G6) |
| 7 | `test_api.ApiSliceTest.test_typed_report_lands_through_the_api` | deleted | `test_api.ApiSliceTest.test_deflection_seal_refused_without_live_deflection`, full loop | G4a §5 | met (G1, G3a, G5, G6) |
| 8 | `test_console_escalations.Escalations.test_HIGH_NEED_sorts_FIRST_the_loud_ones_the_seat_meets_first` | deleted | full loop; `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` | G4a §5 | met |
| 9 | `test_oidc_expiry.ExpiryValidation.test_finite_future_expiry_is_accepted` | **left** | — | G4a §5 DELETE; §4 reading 5 | the hand's reading binds: "the oidc signer control KEEP (PR-17)" (BL G4a line; the brief) |
| 10–15 | `test_console.ConsoleReadPathTest.{test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports, test_TERMINAL_cards_are_not_in_the_operators_work_queue, test_an_EMPTY_report_nobody_shredded_is_not_called_shredded, test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update, test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards, test_the_queue_sorts_by_the_LAWS_secondary_key}` | deleted ×6 | nothing caught | G4a §5 DELETE-IF | met (G6: no G6a or G6b σ reddened any of them) |
| 16 | `test_console.ConsoleReadPathTest.test_a_card_with_NO_REPORTS_is_a_phantom_in_NEITHER` | **left** | — | G4a §5 DELETE-IF | **KEEP**: G6b σ 258 reddened it; no E\* went red |
| 17 | `test_human_act_actor.HumanActActor.test_a_WHITESPACE_reporter_ref_lands_as_ANONYMOUS_and_SEALS` | **left** | — | G4a §5 DELETE-IF | **KEEP**: G1-004 reddened it with E\* red 0 |
| 18 | `test_api.ApiSliceTest.test_emergency_text_returns_redirect_flag` | **left** | — | G4a §5 FOLD | **KEEP**: G1-091 reddened it with E\* red 0 (E\* checked B1+B2) |
| 19 | `test_console_escalations.Escalations.test_a_HIGH_NEED_person_APPEARS_flagged_and_a_REACHED_one_does_NOT` | **left** | — | G4a §5 FOLD | **KEEP**: G3b-145 and G3b-163 each reddened it with E\* red 0 |
| 20 | `test_console_escalations.Escalations.test_a_RESOLVED_task_DROPS_OUT_of_the_open_queue` | folded | full loop (step ⑧) | G4a §5 | met |
| 21 | `test_console_escalations.Escalations.test_a_SUPPRESSED_obligation_APPEARS_with_its_REASON` | folded | living loop ONE_INCIDENT_IS_CARRIED | G4a §5 | met |
| 22 | `test_console_escalations.Escalations.test_the_RESOLVE_route_CLOSES_the_task_and_the_SEAL_NAMES_THE_HUMAN` | folded | `test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person` | G4a §5 | met |
| 23 | `test_console_notices.ConsoleNoticesTest.test_a_DRAFT_notice_names_no_approver` | folded | full loop (step ④'s draft-stage read) | G4a §5 | met |
| 24 | `test_console_notices.ConsoleNoticesTest.test_a_SIGNED_notice_reads_the_ARTIFACT_BYTES_not_a_rendering` | folded | `test_console_instruction.InstructionRoute.test_a_SIGNED_notices_words_CANNOT_BE_RETYPED` | G4a §5 | met |
| 25 | `test_console_notices.ConsoleNoticesTest.test_a_gateway_accepted_rung_is_PRESUMED_and_claims_NO_read` | **left** | — | G4a §5 FOLD (no condition) | story: see §Folds not made |
| 26 | `test_console_notices.ConsoleNoticesTest.test_an_UNSIGNED_notice_reads_its_OWN_COLUMNS_and_says_so` | folded | full loop (step ④'s draft-stage read) | G4a §5 | met |
| 27 | `test_console_notices.ConsoleNoticesTest.test_the_OPERATORS_TYPED_LINE_rides_the_read_AND_the_body` | **left** | — | G4a §5 FOLD | met; story: see §Folds not made |
| 28 | `test_console_notices.ConsoleNoticesTest.test_the_read_NEVER_RE_RENDERS_a_notice_that_was_SIGNED` | folded | `test_console_instruction…test_a_SIGNED_notices_words_CANNOT_BE_RETYPED` | G4a §5 | met |
| 29 | `test_health_seam.HealthSeam.test_the_members_notice_page_is_not_shadowed` | **left** | — | G4a §5 FOLD (no condition) | story: see §Folds not made |
| 30 | `test_human_act_actor.HumanActActor.test_the_QUARANTINE_SURFACE_shows_the_REFUSAL_in_the_MACHINES_VOICE` | **left** | — | G4a §5 FOLD | **not established**: G5 σ 030 names T's module with 5 unnamed reds |
| 31 | `test_oidc_expiry.ExpiryValidation.test_existing_sixty_second_skew_is_preserved` | **left** | — | G4a §5 FOLD | met; story: see §Folds not made |
| 32 | `test_reason_visible.Routes.test_the_operators_words_are_sealed_exactly_as_typed` | **left** | — | G4a §5 FOLD | met; the report leaves the host E unnamed ("the batch names the host"), and the batch list names none |
| 33 | `test_console_approve.ApproveRoute.test_a_PENDING_APPROVAL_notice_IS_approvable` | deleted | `test_console_reject.RejectRoute.test_a_REFUSAL_AGAINST_A_MOVED_NOTICE_is_REFUSED_by_the_CAS` | G4b §5 | met |
| 34 | `test_console_holds.Holds.test_a_SERVED_or_DISCHARGED_audience_is_NOT_a_hold` | deleted | `test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`, `…test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO` | G4b §5 | met (G4a-147: E\* red 6) |
| 35 | `test_console_freeze.FreezeRoute.test_a_CAMPUS_LIFT_never_claims_OPEN_while_the_PLATFORM_stands` | **left** | — | G4b §5 FOLD | **KEEP**: G4a-174 (E\* red 0) and G3a F3 (red 4/0; names T) |
| 36 | `test_console_freeze.FreezeRoute.test_the_ANSWER_IS_THE_POSTURE_READ_the_strip_already_makes` | **left** | — | G4b §5 FOLD | **KEEP on G6b σ 141** (E\* red 0 in the modules run) |
| 37 | `test_console_freeze.FreezeRoute.test_the_LIFT_is_a_NEW_EPISODE_never_an_erasure` | **left** | — | G4b §5 FOLD | **KEEP on G6b σ 141** |
| 38 | `test_console_holds.Holds.test_the_read_reports_ALL_FOUR_holds` | folded | `test_console_holds.Holds.test_THE_LOOP_CLOSES` | G4b §5 | met (G4a-149: E\* red 3) |
| 39 | `test_console_quarantine.Quarantine.test_a_DESTROYED_report_is_SEEN_and_a_NAMED_HUMAN_LANDS_it` | **left** | — | G4b §5 FOLD | **KEEP**: G4a-180/182/184 and G1-023/060/091, all with E\* red 0 |
| 40 | `test_console_quarantine.Quarantine.test_an_OVERFLOWED_re_entry_SEALS_NOTHING_and_the_LIMIT_IS_DECLARED` | **left** | — | G4b §5 FOLD (gap pin) | met; its docstring line 1228 carries **⚑ HIS** |
| 41 | `test_stale_clock.StaleClock.test_the_beat_carries_the_clock` | folded | living loop ONE_INCIDENT_IS_CARRIED | G4b §5 | met |
| 42 | `test_stale_clock.StaleClock.test_the_routed_clock_is_IDEMPOTENT_across_beats` | folded | living loop ONE_INCIDENT_IS_CARRIED | G4b §5 | met |
| 43 | `test_paging.PageLane.test_j_the_beat_carries_the_page_organ` | **left** | — | G4b §4 DELETE-IF | met; it is the named witness of `exchange/CAPABILITY_LEDGER.md` row I-10 |
| 44 | `test_triage_exits.TriageExits.test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO` | **left** | — | G4b §4 DELETE-IF | met; it is a gap pin cited by name |
| 45 | `test_verification.Attestation.test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge` | deleted | nothing caught | G4b §4 DELETE-IF | met |

## The re-derivations — the method, and one line per conditional row

**The method, and where I went past the brief's letter.** The brief says to search the named group's report for the test's name. I did that for all 15 reports. Other reports name only five of my 40 conditional rows: G3a names CAMPUS_LIFT (σ F3) and ANSWER (context, not a σ), and G8 names gateway_accepted.

That search is incomplete, because the reports record other-module reds by **count**. G1's appendix is an example: "red all/G1 1/0, E\* 0" on σ 004. The machine ledgers the reports print from do carry the names, so I also searched them for every name. The ledgers are G1 `4540/ledger/*.json`, G2a `4541/ledger.json`, G2b `4542/ledger.jsonl`, `ledger2.jsonl` and `brest.jsonl`, G3b `4518/results/*/*.json`, G6a `4538/runs/*/record.json`, G6b `4539/ledger/*.json`, and G4a `g4a/ledger{,_b}.jsonl`. The driver is `scratchpad/4556/rederive.py` and its output is `rederive.out`.

The extension can only turn a row into KEEP; it never adds a deletion. The E\* list is the named 172: four copies agree (`4541/estar.json` = `4518/estar.json` = `4540/estar_named.json` = `g4a/estar.json`, 172 each). Doctrine §8.8's 23 were counted as well. On every σ that makes a row KEEP, the §8.8 count is 0 too, so no verdict depends on which list is used.

**Three ledgers are lost:** G3a (`4517/` does not exist), G4b (re-emitted from context) and G5 (re-typed). For those I read the report text only. I took a report as speaking about T when it names T, or when it names T's module or class with reds left unnamed. Otherwise it is silent, and the batch list's reading ("the hand takes the conditions as met where the read ledgers are silent") applies.

**G4a rows:**
- #6 channel_and_tier (G1, G3a, G5, G6). The machine ledgers have no σ reddening it outside G4a. The G3a and G5 reports are silent. → met.
- #7 typed_report (G1, G3a, G5, G6). The same. → met.
- #8 HIGH_NEED_sorts (G1, G2, G3a, G3b, G5, G6). G3b-153 (E\* red 2) and G3b-285 (E\* red 44) redden it, never alone. G1, G2, G6 and G3a are silent. → met.
- #10–15, the six test_console reads (G6). G6a's and G6b's ledgers have no σ that reddens any of them. → met. This agrees with the batch list's G6b line.
- #16 phantom (G1, G5, G6). **G6b σ 258** is `0113:61 VIEW card_triage_signals: a card with no report is excluded (phantom)`, appendix line 525: `[3-] :: - || console×1`. Its record reddens T, and no E\* is red in any module it ran. Its `-` flag means E\*-core was not run, because only non-G6 tests went red. So "every E reddens on it" is not established, and T is the only measured witness. → **KEEP**.

  The batch list's G6b line says "G4a's DELETE-IF rows: met … (none reddened them)". G6b's own ledger contradicts it for this one row.
- #17 WHITESPACE (G1, G3a, G5, G6). **G1-004** `intake_report-a-blankref` (appendix line 676: `1/0 | 0`) reddens T. Its message is "the reports column kept blanks while the chain said `anonymous`". `estar_red` is []. → **KEEP**.
- #18 emergency_text (G1, G3a, G5, G6). **G1-091** `tripwire_hit-c-match` (line 763: `20/12 | 0`) reddens T. It ran B1 (living and full loop) and B2 (test_api, test_console_quarantine), and `estar_red` is []. → **KEEP**.
- #19 HIGH_NEED_person. **G3b-145** `derive_unreached-a` and **G3b-163** `_REACHED-c` each redden T with 0 E\* red. → **KEEP**.
- #20 RESOLVED_task (+G4b). G3b-161 (E\* red 2) and G3b-285 (44) redden it, never alone. The G4b report names none of test_console_escalations' tests; its ledger is lost. → met.
- #21 SUPPRESSED. Only G3b-285 (44) reddens it. → met.
- #22 RESOLVE_route (+G4b). G3b-161 (2) and G3b-285 (44). The G4b report is silent. → met.
- #23, 24, 26, 27, 28, the notices tests (G1, G2, G3a, G3b, G5, G6). No machine-ledger σ outside G4a reddens them. The G3a report's compose, draft and token σ that have E\* red 0 all name their other-module reds by module: C4 "+2 `test_send_worker`", C9/C13 "+ `test_reason_visible::Acts`", C15 `test_confession`, DR2–DR4 `test_lifecycle`, T24/T25 "+1 `test_console_approve`". None of those names T's module. → met.
- #30 QUARANTINE_SURFACE (G5, G6). The G5 appendix row 030 (report line 806) reads `store/fold.py` · `fold_staging` · b | a human-act literal without its human no longer refused | caught only in the extra-coverage pass (test_human_act_actor: 5 red). It names T's own module, leaves the 5 tests unnamed and states no E\*. G4a's trace shows T's body runs `store/fold.py::fold_staging`. → **not established**; left.
- #31 skew, #9 finite_future (G3a). G3a's only σ over T's G3a code (`has_visible_character`) are R1 (E\* red 5) and R2 (E\* red 11). → met.
- #32 operators_words (G3a, G4b, G5, G6). G3a F1 names "+3 in `test_reason_visible::Acts`". T is in class `Routes`, so the report is silent about T. → met.

**G4b rows** (conditions G1, G2, G3a, G3b, G4a, G5):
- #33 PENDING_APPROVAL. G3b-285 (E\* red 44). G3a T24/T25 name "+1 `test_console_approve`". Those two are σ in `token.py::load_token`, and T's traced body runs no `load_token`: its G3a code is `commit_fields` and `snapshot_commitment` only (`g4a/map.json`). → met.
- #34 SERVED_or_DISCHARGED. G4a-147 (E\* red 6: ONE_of_TWO, THE_LOOP_CLOSES, resolving_a_notice_ENDS, DISCHARGE_seals, IN_FLIGHT_refusal, LAST_obligation). G4a's report §4 says "stands on G4a's σ". → met.

  R-1 inverted TWO_OF_THE_FOUR after G4b's pin. I checked it at the tip, and it still asserts `len(got["unserved"]) == 1` over the owed audience, which is leg (a).
- #35 CAMPUS_LIFT. **G4a-174** (E\* red 0; the G4a report §4 says "turns it into KEEP"). **G3a F3**, report line 88, reads "red 4/0 … (+ `test_console_freeze…CAMPUS_LIFT_never_claims_OPEN…`)". → **KEEP**.
- #36 ANSWER. On the named groups, G4a-173 (E\* red 5) and G4a-175 (1) → met. **G6b σ 141** (`0083:407 TRIGGER tenant_send_freeze_is_an_episode`, appendix line 408: `[6-] :: - || console_freeze×4, console_posture×4, freeze×4`) reddens T. test_console_freeze's own E\* stayed green in that run, and E\*-core was not run. G6 is not among the groups the batch list names for G4b. I still left T: deleting it would drop the only measured witness of σ 141. → **KEEP**.
- #37 LIFT. The same G6b σ 141. → **KEEP**.
- #38 ALL_FOUR. G4a-149 (E\* red 3) → met.
- #39 DESTROYED. **G4a-180, -182, -184** (G4a report §4: "turns it into KEEP"), and also **G1-023, -060, -091**, all with E\* red 0. → **KEEP**.
- #40 OVERFLOWED. G1-054/056/067/069 each have E\* red 3. → met.
- #41 beat_carries_the_clock, #42 routed_clock, #43 paging j, #44 UNCONFIGURED, #45 IN_FLIGHT. No machine ledger has a σ reddening them. G3a, G4b and G5 are silent. → met.

## The folds — what moved where

Every fold begins with a comment in E naming the folded test by its full name. The new SQL carries its own `tenant_id = %s`.

- **#20 → full loop, step ⑧.** After the existing close-and-seal assertions, the task row is read back: `resolved_at` is set, `resolved_by` is `SEAT`, and `resolved_reason` holds the typed words ("knocked on the door").
- **#21 → living loop, the beat-2 queue read.** Added: `{member_ref: reason}.get(NADIA) == "endpoint_suppressed"`. The member who said STOP is still owed, with her reason.
- **#22 → SECOND_close.** The first close now keeps its response, and its `resolved_by == APPROVER` is asserted. At the end, E asserts four things. The row's `resolved_by` is the session operator. The one staged seal carries `_actor {human, APPROVER}`, `resolved_by`, `member_ref` and `opened_reason == "unreached_timeout"`. `fold_staging`, then exactly one sealed row, `("human", APPROVER)`. `card_id` is not None and `_actor` is not in the payload.
- **#23 and #26 → full loop, step ④'s draft-stage `shown` read.** The read now asserts `approval is None`, `words.source == "notice_columns"` and `words.refusal is None`. It also asserts `words.body == render_body(conn, T1, notice)`. `render_body` is imported.
- **#24 and #28 → `test_console_instruction…test_a_SIGNED_notices_words_CANNOT_BE_RETYPED`.** Its final read runs under `mock.patch(…notice_read.render_body, return_value=POISON)`. It asserts zero renders for the signed notice and `words.refusal is None`, and it asserts `words.body` equals the approval artifact's `rendered_body`, read from the store. The control is a second drafted notice, which must come back as `POISON`. Added: `from unittest import mock` and a `POISON` constant.
- **#38 → THE_LOOP_CLOSES, a read before any release.** The added assertions: `card_id`, overlay `contact_attempted`, no `base`, the overlay in `live_overlays`, `unserved == [{0, unserved}]`, the in-flight id equal to `[notice]`, and the open task equal to `[task]`.
- **#41 → living loop, after beat 1.** Added: `assertIn("notice_tasks", b1["stale"])`. E already asserted `errors == {}` and read `routed_tasks` and `workorder`.
- **#42 → living loop, after beat 2.** Added: `_routed_tasks(card) == [True]` after the second sweep. E already had "second beat routed_tasks 0" and the one-row unpacking `[escalated] = …report.stale_escalated`.

  **Disclosed:** at G4b's own tree (`30c6f776`), and at the tip, E already carried two of T's three claims. The one-line addition is the third, "no duplicate task".

**Folds not made, and why (the brief: "If E cannot carry it without changing its story, do not fold: leave T, report why"):**
- **#25 gateway_accepted.** T drives the private `_classify` over every delivery state, an unknown one included. E, the full loop, already asserts the three rungs its own journey meets. Carrying the whole table would put a unit call over synthetic states inside a journey that drives public entries.
- **#27 OPERATORS_TYPED_LINE.** The full loop never types an instruction. Carrying this means adding a new operator act to the journey, whose sealed-chain census is pinned (`SEALED_CHAIN`).
- **#29 members_notice_page.** The fold the report describes is "the E fetches its page once with the console mounted". That means mounting a console build onto the shared FastAPI app inside a lifecycle or notice-page E, which is test_health_seam's `setUpClass` machinery and a different story.
- **#31 skew.** T pins the boundary at a fixed `now` to a quarter second (`1699999940` admitted, `1699999939.75` refused). E, `test_session_oidc…test_an_EXPIRED_token_is_refused`, crosses on the wall clock through the route. It cannot hold that boundary without patching time.
- **#32 operators_words.** G4a §5 says the claim "moves into an E that throws the freeze through the route … the batch names the host". Neither the report nor the batch list names one, and choosing one would be my own reading.
- **#40 OVERFLOWED** is a gap pin, and its declared-limit assertion must move and never vanish. Its docstring carries **⚑ HIS** (`test_console_quarantine.py:1228`, "**⚑ HIS:** either `quarantine` joins 0002's …"). Deleting T or moving that line makes a `-` line carrying ⚑, and THE_HANDOFF §4.7 check 5 refuses that.

**Deletions I declined, and why:**
- **#43 paging j.** `exchange/CAPABILITY_LEDGER.md` row I-10 names `tests/test_paging.py::PageLane::test_j_the_beat_carries_the_page_organ` as its witness. `test_capability_ledger` refuses a witness that is not defined; its header's check 3 says so. I deleted the test and then restored it (`git checkout --`) before the run. The brief bars me from editing the ledger, and the oracle must stay green.
- **#44 UNCONFIGURED.** Two files cite it by name as the witness of a declared gap: `crucible/BOOK_V_THE_GAP_LIST.md:727` and `packages/spine/escalation.py:108` (the `_CARD_WAITING_BASES` comment: "organ 6's calendar seam reports `unconfigured` on every campus (witnessed by … `test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO`)"). The batch list's rule is that a gap pin's declared limit moves and never vanishes, and a "nothing caught" row has no E to move it into. I deleted it and restored it before the run.

**Other edits, disclosed.** None changes a check.
- Dead code left behind by the removals was removed. In `test_console_notices` that was the `mock` and `render_body` imports, `POISON` with its comment, the `_sealed_body` helper and the orphaned header "3 · a draft names no one". In `test_stale_clock` it was the `beat` import and the "THE ORGAN" header. `scratchpad/4556/deadnames.py` reports no other name newly unused.
- Four dated notes were appended to module docstrings whose enumerations announced a moved or deleted property (THE_HANDOFF §3.15): `test_console_notices`, `test_console_escalations`, `test_verification` (property 7) and `test_stale_clock`.

## Evidence

**1. Modules before and after.** Each ran in one process as `SPINE_TEST_WORKER=4556 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> python3 -m unittest packages.spine.tests.<m>`, via `scratchpad/4556/runmods.sh`. "Before" is `base/summary.txt` at the tip. "After" is `final/summary.txt`, run on the **committed** bytes with a clean tree.

| module | before | after |
|---|---|---|
| test_api | Ran 23 tests in 35.557s · OK | Ran 21 tests in 37.654s · OK |
| test_console | Ran 55 tests in 16.104s · OK | Ran 49 tests in 17.737s · OK |
| test_console_escalations (E) | Ran 20 tests in 16.663s · OK | Ran 16 tests in 18.328s · OK |
| test_console_notices | Ran 16 tests in 16.295s · OK | Ran 12 tests in 17.822s · OK |
| test_console_approve | Ran 12 tests in 18.917s · OK | Ran 11 tests in 17.509s · OK |
| test_console_holds (E) | Ran 27 tests in 20.855s · OK | Ran 25 tests in 21.476s · OK |
| test_stale_clock | Ran 23 tests in 17.636s · OK | Ran 21 tests in 16.611s · OK |
| test_verification | Ran 20 tests in 18.622s · OK | Ran 19 tests in 17.795s · OK |
| test_console_lexicon | Ran 19 tests in 0.326s · OK | Ran 17 tests in 0.368s · OK |
| test_console_panel_sentences | Ran 16 tests in 0.091s · OK | Ran 15 tests in 0.100s · OK |
| test_member_surface_floor | Ran 5 tests in 0.001s · OK | Ran 4 tests in 0.001s · OK |
| test_full_loop_rehearsal (E) | Ran 1 test in 17.909s · OK | Ran 1 test in 17.947s · OK |
| test_living_loop (E) | Ran 20 tests in 42.612s · OK | Ran 20 tests in 35.603s · OK |
| test_console_instruction (E) | Ran 12 tests in 19.753s · OK | Ran 12 tests in 18.107s · OK |
| test_console_reject (E) | Ran 14 tests in 19.509s · OK | Ran 14 tests in 18.188s · OK |
| test_session_oidc (E) | Ran 40 tests in 39.265s · OK | Ran 40 tests in 37.972s · OK |
| test_lifecycle (E) | Ran 35 tests in 20.490s · OK | Ran 35 tests in 19.776s · OK |
| test_notice_page (E) | Ran 18 tests in 20.619s · OK | Ran 18 tests in 21.198s · OK |
| test_paging (restored, untouched) | Ran 12 tests in 17.573s · OK | Ran 12 tests in 16.862s · OK |
| test_triage_exits (restored, untouched) | Ran 36 tests in 17.966s · OK | Ran 36 tests in 17.089s · OK |
| test_suite_integrity | Ran 6 tests in 29.252s · OK | Ran 6 tests in 28.949s · OK |
| test_archmap | Ran 13 tests in 4.623s · OK | Ran 13 tests in 4.563s · OK |
| test_tenancy_guard (SQL added in tests) | — | Ran 11 tests in 19.461s · OK |
| test_capability_ledger | — | Ran 3 tests in 0.546s · OK |
| test_fictional_register | — | Ran 13 tests in 8.897s · OK |

The baseline also ran test_health_seam 31, test_oidc_expiry 11, test_human_act_actor 10, test_reason_visible 22, test_console_freeze 15 and test_console_quarantine 25, all OK. None of those modules was changed.

**Vitest.** `npm --prefix web test`, after `npm --prefix web ci` from the tracked lock. Before: `Test Files  10 passed (10)` / `Tests  281 passed (281)`. After: `Test Files  10 passed (10)` / `Tests  280 passed (280)`. Exit 0 both times.

**statespec_shards.** `python3 -c`-style driver `scratchpad/4556/shards.py`, which runs `discover()` → `partition(m, 6)` → `check_complete`. Its main was not run. Before and after, byte-identical output: `modules=129 shards=6 sizes=[22, 22, 22, 21, 21, 21] check_complete=[]`.

**archmap.** `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0, before and after.

**2. Red-first, on my own bytes.** Driver: `scratchpad/4556/redfirst.py`; ledger `redfirst/ledger.jsonl`, one `.diff` and `.log` per run. For every run the driver:
1. asserted the product file was clean;
2. applied one σ and recorded its `@@` count (1 in every run);
3. ran the named E;
4. ran `git checkout --` on the file;
5. asserted the file equal to HEAD again by `git diff --quiet` and by an unchanged sha256.

Every run reads `restored True`. G4a σ are the investigator's saved diffs (`g4a/sigma/G4a-nnn.diff`); each applied cleanly at the tip. G4b's σ diffs are lost, so **R-nnn** runs are my reconstructions from the G4b report's one-line descriptions, **disclosed as such**.

| run | σ | E run | result (verbatim) | where E failed |
|---|---|---|---|---|
| fold #20 | G4a-141 (`escalation_read` open-queue predicate dropped) | full loop | Ran 1 test … FAILED (failures=1) | :856 "the closed task is still on th[e live queue]" (E's own leg, as the ledger said) |
| fold #21 | G4a-212 (reason → "unreached") | living loop ONE_INCIDENT_IS_CARRIED | FAILED (failures=1) | :833 `'unreached' != 'channel_failed'` |
| fold #22 | G4a-012 (handle and display name swapped) | SECOND_close | FAILED (failures=1) | :782 `'Dean Rivera' != 'dean-rivera'`, **the folded assertion** |
| folds #23, #26 | G4a-169 (a draft given an approval block) | full loop + instruction SIGNED | Ran 2 tests … FAILED (errors=2) | pydantic `ValidationError … for Approval` (crash-shaped, as G4a §4 reading 4 says) |
| folds #24, #28 | G4a-162 (`_words` never takes the signed path) | instruction SIGNED | FAILED (failures=1) | :387 `'notice_columns' != 'signed_artifact'` |
| fold #38 | G4a-149 (`_IN_FLIGHT` truncated) | THE_LOOP_CLOSES (after the fold) | FAILED (failures=1) | :733 `[] != ['d9af…']`, **the folded in-flight assertion** |
| — control | G4a-149 | THE_LOOP_CLOSES at **HEAD** (a copy of the pre-fold module) | Ran 1 test … **OK** | green before the fold; the fold adds the catch |
| fold #41 | R-302′: `sweep_stale` returns `"notice_task"` for `"notice_tasks"` | living loop (after the fold) | FAILED (failures=1) | :740 `'notice_tasks' not found in {…}`, **the folded assertion** |
| — control | R-302′ | living loop at **HEAD** | **OK** | green before the fold |
| fold #42 | R-243: `_open` skips the `report.stale_escalated` staging insert | living loop | FAILED (errors=1) | :768 `not enough values to unpack (expected 1, got 0)` |
| fold #42 | R-245′: `_open` answers 1 for a deduplicated conflict | living loop | FAILED (failures=1) | :756 `1 != 0 : the second beat re-opened the routed clock` |
| delete #6 | G4a-081 (tier → authenticated_member) | full loop | FAILED (failures=1) | :581 `('authenticated_member', 'member_web') != ('unverified', 'member_web')` |
| delete #6 | G4a-102 (channel → member_sms) | full loop | FAILED (failures=1) | :581 `('unverified', 'member_sms') != …` |
| delete #7 | G4a-099 (redirect flag inverted) | test_api `test_deflection_seal_refused_without_live_deflection` | FAILED (failures=1) | :327 `True is not false` |
| delete #8 | G4a-140 (`ORDER BY high_need DESC` dropped) | full loop + living loop | Ran 2 tests … FAILED (failures=2) | "high-need does not sort first" in both |
| delete #34 | G4a-147 (served audiences listed as holds) | holds `resolving_a_notice_ENDS_ITS_AUDIENCE_TOO` + TWO_OF_THE_FOUR | Ran 2 tests … FAILED (failures=1) | :460 in resolving_a_notice (TWO_OF_THE_FOUR stays green on this σ; the ledger says the same) |
| delete #33 | R-293: the approve route's pre-read admits only `state = 'draft'` | reject `REFUSAL_AGAINST_A_MOVED_NOTICE_is_REFUSED_by_the_CAS` | FAILED (failures=1) | :528 `404 != 200` |

Green after each hunk was restored: `final/summary.txt` (the table above) ran on the committed bytes. The driver asserted the restore every time.

The DELETE sample is **five tests** (#6, #7, #8, #33, #34) over **seven σ runs**. The "nothing caught" deletions have no σ to re-apply.

**3. Tree, checker, push.**
- `git status --porcelain` in the worktree after the commit: empty. The only untracked-but-ignored content is `web/node_modules/`, from `npm ci` (`web/.gitignore: node_modules/`).
- `python3 evals/check_landing.py --base origin/main --head HEAD`: exit 0, last line `check_landing: ✓ all five checks clean`. Its lines include `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`, `trailers: ✓ 1 commit(s)` and `person-data: ✓ clean over 157 added line(s) in 8 file(s)`. It ran again immediately before the push, and the push was gated on it with `|| exit 1`, not through a pipe.
- The push printed `* [new branch] claude/batch-console-4556 -> claude/batch-console-4556`, with push exit 0.
- `git interpret-trailers --parse` on the message gives the contiguous block `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051` / `Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>` / `Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N`.

  **Disclosed:** the brief's co-author line reads `Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`. I used the harness's attribution line, which adds "(1M context)" and matches main's recent commits. check_landing parsed it clean.

**Files changed.** Counts come from `git diff --numstat origin/main HEAD`. Line count and sha256 (first 16 hex) are of the committed blob.

| file | +/− | lines | sha256 |
|---|---|---:|---|
| `packages/spine/tests/test_api.py` | +0 −30 | 585 | 8da53eaf2a1489b2 |
| `packages/spine/tests/test_console.py` | +0 −231 | 2111 | a7a2ac22dbe6ec4b |
| `packages/spine/tests/test_console_approve.py` | +0 −14 | 402 | 56acbe43e41c6397 |
| `packages/spine/tests/test_console_escalations.py` | +35 −147 | 934 | d0de8cbf9100d2a5 |
| `packages/spine/tests/test_console_holds.py` | +17 −35 | 1182 | 7d22579bc12cec5d |
| `packages/spine/tests/test_console_instruction.py` | +38 −2 | 410 | 64c5a94629bdbb8d |
| `packages/spine/tests/test_console_lexicon.py` | +0 −37 | 1298 | f549812d68244795 |
| `packages/spine/tests/test_console_notices.py` | +6 −95 | 412 | 7f17fd882ba40bf1 |
| `packages/spine/tests/test_console_panel_sentences.py` | +0 −10 | 1281 | c93a75a982cff6cb |
| `packages/spine/tests/test_full_loop_rehearsal.py` | +33 −0 | 1081 | d00975e7bf191c07 |
| `packages/spine/tests/test_living_loop.py` | +20 −0 | 2862 | 8df92443bcdc3e52 |
| `packages/spine/tests/test_member_surface_floor.py` | +0 −11 | 306 | 6b5fbd62dc8c13b4 |
| `packages/spine/tests/test_stale_clock.py` | +4 −32 | 601 | 45e463e04b99a55e |
| `packages/spine/tests/test_verification.py` | +4 −25 | 1028 | ed534d6c93c098bf |
| `web/src/console/CaseRoom.test.tsx` | +0 −9 | 1158 | 4bed88ebcd15a832 |

Shortstat: `15 files changed, 157 insertions(+), 678 deletions(-)`. No product file, no sealed file, no record, no `exchange/` file changed. The capability ledger is unedited.

**Proposed ledger rows:** none are needed. The one test the ledger names (#43) was left in place. If a later batch deletes it, I-10's witness has to be re-pointed in the same landing; that choice is the orchestrator's.

## What the brief asked that I did not do, and why

- **Delete or fold all 45 rows.** 18 rows were left; the table gives each reason. Two were deletions my own checks refused: #43, the capability-ledger witness, which would have turned the oracle red, and #44, the gap pin cited by name.
- **"FOLD … the smallest edit inside E that makes E red under the σ T caught."** In the #20, #21, #23, #24, #26, #28 and #42-R243/R245 runs, E was already red under the report's σ before the fold, at E's own earlier assertion. That is the report's premise ("every σ that reddens T also reddens E"). So those runs show E red with the fold in place, not red *because of* the fold. The fold's own line is the red for #22, #38 and #41. For #38 and #41, the pre-fold HEAD copy of E is green under the same σ.
- **"Re-apply the report's σ hunk (its appendix gives the file, line and old/new text)."** G4b's appendix is lost, and so are its σ diffs. R-243, R-245′, R-293 and R-302′ are my reconstructions from its descriptions, and each is labelled as such.

## Open concerns

1. **The G6b-versus-batch-list contradiction** (#16). The batch list's G6b line says no G6b σ reddened G4a's DELETE-IF rows. G6b's own ledger says σ 258 reddened `…phantom_in_NEITHER` (appendix line 525, `console×1`). I followed the ledger.
2. **G6 is not among the named conditions for G4b's rows,** yet G6b σ 141 reddens #36 and #37, and I left both. On σ 141 and σ 258, E\*-core (`test_living_loop`, `test_walk_join`, `test_full_loop_rehearsal`) was not run. So "no E catches it" is measured over the modules G6b ran, not over every E\*.
3. **The report-only groups are silent by loss, not by measurement.** G3a (`4517/` absent), G4b (re-emitted) and G5 (re-typed; for example σ 022/023 over `store/envelope.py` and most `worker.py` σ read "counts (in the lost scratch; not re-derived)"). Every row marked "met" rests on the batch list's reading that silence means met. For the rows that run `worker.py`'s beat (#41, #42, and #45's shared helpers), the G5 σ over `beat.organ` (155) and `_stop_requested` (120) have unnamed reds.

   The G5 report has no σ on `worker.py`'s `organ()` unconfigured branch (`:1519-1521`), and that is the branch #43 and #44 assert. "Nothing caught" there is the absence of a σ, not a measured absence of signal. Both tests were left for other reasons.
4. **#40 OVERFLOWED and #43/#44** can only leave by a founder or orchestrator act. For #40, the ⚑ line is his. For #43, the ledger row must be re-pointed first. For #44, `crucible/BOOK_V_THE_GAP_LIST.md:727` and `escalation.py:108` cite it by name.
5. **Stale cites left in dated records** name tests this batch removes: `exchange/journey2-wiring-2026-09-24/*`, `exchange/instruments-2026-09-24/MAKER-REPORT-4424.md:120`, `exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md:85` and `evals/records/door-the-reason-guard-the-removal-2026-08-31.md:104`. They are append-only history, so I did not touch them.
6. **Parallel batches.** Makers 4554, 4555 and 4557 are cutting sibling batches from the same tip. Their folds may also edit `test_full_loop_rehearsal.py` and `test_living_loop.py`, where mine add 33 and 20 lines, so a textual conflict at landing is possible. That is the orchestrator's sequencing.
7. **P58** asserted the sentence "it cannot prove the line RENDERS" in its own module header. The sentence stays in the header; only its pin is gone, as doctrine §8.6 rules.

## Cost

- **Tokens:** about 0.55 M by the context counter. It read 15,000,000 at the start and 14,451,634 after the push. This is an approximation from the counter, not a metered figure.
- **Tool calls:** about 110, counted from my transcript. The count is approximate.
- **Agents spawned:** 0.
- **Wall time:** 2026-09-25T17:02:49Z (the first command) to 17:57:41Z (the push confirmed and the clock read). The report was written after that.
- **Local compute.** Each figure is the sum of the `Ran … in Ns` figures in its summary file or ledger, computed with `bc` and `python3`. Container start-up and stop are not included.

  | pass | modules | time |
  |---|---:|---:|
  | baseline | 28 | 520.8 s |
  | after-run | 25 | 509.1 s |
  | final run | 25 | 430.8 s |
  | red-first | 17 σ runs | 373.5 s |

  Vitest ran twice; its own `Duration` lines read `30.08s` before and `29.88s` after.
- **Deliberately not delegated:** everything. The brief bars sub-agents.
