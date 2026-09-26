*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# BYPASS DOOR 4571 — the deletion batch as one landing (`claude/land-deletion-batch-2026-09-25` @ `e4b8af5e`)

*Door 4571 (Claude Opus 5.5). Brief: `…/546409d0-…/scratchpad/briefs/batch-bypass-DOOR-4571.md`. I made nothing that lands and spawned no agents. I did not touch the landing branch, its worktree, or main. Every sabotage (σ) was applied in one of my two throwaway detached worktrees (`…/.libration-platform-worktrees/bypass-4571-tip` at `e4b8af5e`, `…/bypass-4571-base` at `8190d3be`), measured, and reversed. Each run record asserts the target file's sha256 equal before and after and `git status --porcelain` empty. Both worktrees were removed at the end. Worker `4571`, container `spine-intake-test-pg-4571`, removed (count 0). Scratch (volatile): `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4571/`. It holds the driver `sab.py`, the batch files `batch_*.tsv`, every σ diff I wrote (`sigma/`), and one `runs/<label>.{json,log}` per run (89 records).*

**Interruption, stated.** A network error cut this run at about 10:09 IST (04:39 UTC), by the coordinator's message. It was not caused by any finding. I resumed at 04:47:02 UTC and checked the state on disk first:
- No σ was applied when the cut hit. Both worktrees read `porcelain 0` at their pinned heads.
- The only run in flight was the no-σ control `CTRL-tip-touched39`. It kept running and finished with a whole record: `Ran 761 tests in 692.044s` / `OK`, rc 0.
- The σ diffs O1–O8 had been written before the cut. O8 was written at the cut, and I read it back whole (one hunk).
- The container had been removed by the driver. The next run's `start_db` recreated it.
- **Nothing was re-run**, because no record was missing or partial.

**The verdict word is the brief's: YES = a weakening found, and it blocks.**

## 1 · The tip and the bytes

- **Pinned.** `git rev-parse --verify e4b8af5e…^{commit}` → `e4b8af5ec9ac3992af350485765d3d1200f4ea2c`.
  - `merge-base --is-ancestor 8190d3be… e4b8af5e…` → rc 0.
  - `git rev-list --count 8190d3be..e4b8af5e` → `11`.
  - The tip was not pushed (the brief).
- **The commits are ten source cherry-picks plus the records commit, not "nine".** `git log --format='%h %s' 8190d3be..e4b8af5e` lists four front commits: `d5d8e599`, `58198c8b`, `ea849a13` and `f286262a`. `f286262a` is maker 4615's second front cure, `d24cbdb7`, which the brief's list of nine does not name (A1).
- **Patch-identical to their sources.** `git patch-id --stable` compared each pick with its source (`patchid.py`). All ten are equal:
  - `d5d8e599`=`2b96f669`, `58198c8b`=`199c7e03`, `ea849a13`=`353394b0`, `f286262a`=`d24cbdb7` (front);
  - `0e9122f1`=`beadafd0`, `e93e804c`=`2e411352`, `6dc4a472`=`b7bc2e7f` (engine);
  - `bfc9a3c9`=`135e65bc`, `d6ec6038`=`c2ed568c` (notify);
  - `c0a5203d`=`e163e359` (console).
- **The whole diff, `packages web`.** `git diff --stat 8190d3be e4b8af5e -- packages web` → `40 files changed, 469 insertions(+), 1655 deletions(-)`.
  - All 40 paths are tests: 39 are `packages/spine/tests/test_*.py`, plus `web/src/console/CaseRoom.test.tsx`.
  - `… --name-only | grep -v '^packages/spine/tests/test_[a-z0-9_]*\.py$'` prints only `web/src/console/CaseRoom.test.tsx`, which is a vitest file. **There is no product byte.**
- **Outside `packages web`,** the only changes are the records commit's 18 paths: 7 door reports and 9 maker reports under `evidence/`, `exchange/CHECKER_CHANGES.md` +18, and `session/HANDOFF_LOG.md` +2.
- **Four batch files also moved on main** between `96a6c051` and the cut base: `test_living_loop`, `test_third_party_verifier`, `test_verification` and `test_walk_front`. The picks applied over them. The restoration proof in §2 is by AST segment, so it does not depend on that.
- **Control runs at the tip, no σ:**
  - the 39 touched Python modules in one process: `Ran 761 tests in 692.044s` / `OK`, rc 0 (`CTRL-tip-touched39`);
  - the fold-receiving E\* modules: `Ran 132 tests in 166.490s` / `OK` (`CTRL-tip-folds`, §4).

## 2 · The deletions matched (derived from the diff, not from any report)

**The count.** `removed.py` takes the AST `test*` methods of every class in the 39 touched Python modules, at `8190d3be` and at `e4b8af5e`:
- `TOTAL files 39 base 828 tip 761 removed 67 added 0`;
- plus one vitest `it(` removed (`git diff … CaseRoom.test.tsx`, line `-  it('shows the act on a draft and on a re-touched pending_approval',`).
- **68 tests removed**: front 7, engine 22, notify 12, console 26 Python + 1 vitest.

**Matched to the reports.** Each share's count is its first maker's table less the restorations its cures and probe list:
- front 38 − 31 = **7** (4555 − 4575's 15, 4591's 12, 4615's 4);
- engine 29 − 7 = **22** (4557 − 4574's 6 + 1);
- notify 16 − 4 = **12** (4554 − 4573's 4);
- console **27** (4556, no cure).

Every removed name matches a row of its share's table. **No deletion lacks a report. No report row was removed without its test.**

| module | share | tests base → tip | removed (name — act per the maker's table, less the cures) |
|---|---|---|---|
| test_adapter_sources | engine | 17 → 16 (−1) | `AdapterClaimsAreSourced.test_the_adapter_directory_is_there` — DELETE (4557 row 6) |
| test_api | console | 23 → 21 (−2) | `ApiSliceTest.test_channel_and_tier_are_server_derived` — DELETE (4556)<br>`ApiSliceTest.test_typed_report_lands_through_the_api` — DELETE (4556) |
| test_cascade | notify | 14 → 10 (−4) | `Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback` — FOLD (4554)<br>`Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED` — FOLD (4554)<br>`Cascade.test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held` — FOLD (4554)<br>`Cascade.test_an_URGENT_notice_is_NEVER_blocked_by_the_missing_timezone` — FOLD (4554) |
| test_cascade_cancel | notify | 22 → 18 (−4) | `CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN` — FOLD (4554)<br>`CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL` — FOLD (4554)<br>`CascadeCancel.test_an_MX_ACCEPT_moves_the_email_row_UP_ONE_RUNG_NEVER_TWO` — FOLD (4554)<br>`CascadeCancel.test_the_WEBHOOK_carries_an_MX_accept_to_the_record` — FOLD (4554) |
| test_cascade_wire | notify | 12 → 11 (−1) | `CascadeWire.test_URGENT_with_NO_campus_clock_still_SENDS` — FOLD (4554) |
| test_console | console | 55 → 49 (−6) | `ConsoleReadPathTest.test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports` — DELETE (4556)<br>`ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue` — DELETE (4556)<br>`ConsoleReadPathTest.test_an_EMPTY_report_nobody_shredded_is_not_called_shredded` — DELETE (4556)<br>`ConsoleReadPathTest.test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update` — DELETE (4556)<br>`ConsoleReadPathTest.test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards` — DELETE (4556)<br>`ConsoleReadPathTest.test_the_queue_sorts_by_the_LAWS_secondary_key` — DELETE (4556) |
| test_console_approve | console | 12 → 11 (−1) | `ApproveRoute.test_a_PENDING_APPROVAL_notice_IS_approvable` — DELETE (4556) |
| test_console_escalations | console | 20 → 16 (−4) | `Escalations.test_HIGH_NEED_sorts_FIRST_the_loud_ones_the_seat_meets_first` — DELETE (4556)<br>`Escalations.test_a_RESOLVED_task_DROPS_OUT_of_the_open_queue` — FOLD (4556)<br>`Escalations.test_a_SUPPRESSED_obligation_APPEARS_with_its_REASON` — FOLD (4556)<br>`Escalations.test_the_RESOLVE_route_CLOSES_the_task_and_the_SEAL_NAMES_THE_HUMAN` — FOLD (4556) |
| test_console_holds | console | 27 → 25 (−2) | `Holds.test_a_SERVED_or_DISCHARGED_audience_is_NOT_a_hold` — DELETE (4556)<br>`Holds.test_the_read_reports_ALL_FOUR_holds` — FOLD (4556) |
| test_console_lexicon | console | 19 → 17 (−2) | `TheLexiconIsTotal.test_the_DELIBERATELY_RAW_set_is_PINNED_to_these_three` — DELETE (4556)<br>`TheLexiconIsTotal.test_the_RULED_RAW_set_is_PINNED_to_these_two` — DELETE (4556) |
| test_console_notices | console | 16 → 12 (−4) | `ConsoleNoticesTest.test_a_DRAFT_notice_names_no_approver` — FOLD (4556)<br>`ConsoleNoticesTest.test_a_SIGNED_notice_reads_the_ARTIFACT_BYTES_not_a_rendering` — FOLD (4556)<br>`ConsoleNoticesTest.test_an_UNSIGNED_notice_reads_its_OWN_COLUMNS_and_says_so` — FOLD (4556)<br>`ConsoleNoticesTest.test_the_read_NEVER_RE_RENDERS_a_notice_that_was_SIGNED` — FOLD (4556) |
| test_console_panel_sentences | console | 16 → 15 (−1) | `TheRuledSurfacesHaveNoOTHERSentences.test_every_UNRULED_SURFACE_carries_its_REASON` — DELETE (4556) |
| test_criteria_declared | engine | 26 → 24 (−2) | `DeclaredDependencies.test_HIGH_NEED_COMES_FROM_THE_ONTOLOGY_NOT_FROM_THIS_CODE` — DELETE (4557 row 1)<br>`DeclaredDependencies.test_THE_UNION_ADDS_TO_WHAT_STEP_3_FOUND` — FOLD (4557 row 19) |
| test_criteria_dedupe | engine | 16 → 14 (−2) | `Dedupe.test_A_LATER_REASON_INVALIDATES_THE_DEDUPED_SET` — DELETE (4557 row 2)<br>`Dedupe.test_DEDUPE_PUTS_THE_PEOPLE_ON_THE_AUDIENCE_AND_KEEPS_THE_REASONS` — FOLD (4557 row 22) |
| test_criteria_expand | engine | 28 → 27 (−1) | `Expansion.test_A_REPEATED_SEED_IS_ONE_SEED` — DELETE (4557 row 5) |
| test_criteria_people | engine | 25 → 23 (−2) | `ResolvePeople.test_A_TIED_SORT_KEY_RESOLVES_TO_THE_SAME_ROWS_EVERY_REPLAY` — FOLD (4557 row 26)<br>`ResolvePeople.test_THE_CARD_BINDING_SURVIVES_INTO_THE_AUDIENCE` — FOLD (4557 row 27) |
| test_criteria_seal | engine | 36 → 34 (−2) | `SealAssessment.test_THE_ENGINES_OWN_VALUES_PASS_THE_LAW_IT_IMPOSES` — DELETE (4557 row 3)<br>`SealAssessment.test_THE_SEAL_CARRIES_EVERY_THRESHOLD_SECTION_5_6_NAMES` — DELETE (4557 row 4) |
| test_damper | front | 60 → 57 (−3) | `DamperTest.test_poison_in_the_queue_never_fails_a_members_report` — DELETE; REDUNDANT via S02/S03 (4575 S08; 4586 A1)<br>`DamperTest.test_under_the_limit_admits_straight_through` — DELETE nothing-caught; E*-red on S03 (4575)<br>`DamperTest.test_volume_never_raises_and_never_refuses` — DELETE nothing-caught; E*-red on S04 (4575) |
| test_freeze | engine | 14 → 13 (−1) | `FreezeEpisodes.test_an_ON_CONFLICT_DO_NOTHING_records_NOTHING` — DELETE (4557 row 12) |
| test_graph_release | engine | 24 → 22 (−2) | `GraphReleaseTest.test_a_CONJECTURE_must_say_how_it_was_PRODUCED` — DELETE (4557 row 9)<br>`GraphReleaseTest.test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology` — FOLD (4557 row 28) |
| test_intake | front | 18 → 16 (−2) | `IntakeSliceTest.test_fold_seals_the_chain` — DELETE, E named: FL (4555 §2)<br>`IntakeSliceTest.test_unverified_report_still_enters` — DELETE nothing-caught; E*-red on S02 (4575 §4) |
| test_member_surface_floor | console | 5 → 4 (−1) | `MemberSurfaceFloorTest.test_this_guard_DISCLOSES_its_own_limit` — DELETE (4556) |
| test_notify_compose | engine | 24 → 21 (−3) | `Composition.test_AN_APPROVAL_BINDS_THE_CURRENT_ASSESSMENT_NOT_A_STALE_ONE` — DELETE (4557 row 15)<br>`Composition.test_AN_APPROVAL_NEEDS_AN_ASSESSMENT_TO_BIND` — DELETE (4557 row 16)<br>`Composition.test_COMPOSITION_BINDS_THE_SEALED_SNAPSHOT` — DELETE (4557 row 17) |
| test_pipeline | front | 83 → 82 (−1) | `DegradedLandingTest.test_a_CLEAN_run_does_not_land_the_card_in_triage` — DELETE, E named: LL (4555) |
| test_proof_chain | engine | 2 → 1 (−1) | `ProofChain.test_THE_WALK_FOLDS_INTO_A_CHAIN_THAT_RECOMPUTES` — DELETE (4557 row 10) |
| test_proof_merkle | engine | 2 → 1 (−1) | `ProofMerkle.test_merkle_root_matches_RFC6962_known_answers` — FOLD (4557 row 29) |
| test_q34_q35 | engine | 3 → 2 (−1) | `Q34Q35.test_the_sweeper_LEAVES_a_notice_whose_clock_has_NOT_passed` — DELETE (4557 row 14) |
| test_route | engine | 30 → 29 (−1) | `RouteSealAndStateTest.test_the_card_MOVE_and_its_EVENT_are_atomic` — FOLD (4557 row 18) |
| test_send_deferral | notify | 9 → 6 (−3) | `Deferral.test_a_row_whose_clock_HAS_passed_is_SENT` — DELETE, E named: LL (4554)<br>`Deferral.test_the_WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED` — FOLD (4554)<br>`Deferral.test_the_release_sweep_LEAVES_A_ROW_THAT_IS_NOT_YET_DUE` — DELETE, E named: LL (4554) |
| test_stale_clock | console | 23 → 21 (−2) | `StaleClock.test_the_beat_carries_the_clock` — FOLD (4556)<br>`StaleClock.test_the_routed_clock_is_IDEMPOTENT_across_beats` — FOLD (4556) |
| test_tranche_stop_law | engine | 42 → 40 (−2) | `TestTheScopeDisclosureAgainstTheReference.test_the_REFERENCES_class_set_has_not_drifted_under_the_pin` — DELETE (4557 row 8)<br>`TrancheStopLaw.test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE` — DELETE (4557 row 7) |
| test_verification | console | 21 → 20 (−1) | `Attestation.test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge` — DELETE (4556) |
| test_walk_front | front | 5 → 4 (−1) | `FrontSeam.test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF` — FOLD into FL ② (4555) |
| web/src/console/CaseRoom.test.tsx (vitest) | console | — (−1 `it(`) | `CaseRoom › §5.6 … shows the act on a draft and on a re-touched pending_approval` — DELETE nothing caught (4556 row 1, V044) |

**The restorations are byte-equal.** `restored.py` takes each test the four share commits removed from `96a6c051` that is present again at the tip, and compares its AST segment (decorator through `end_lineno`, sha256) at `96a6c051` and at `e4b8af5e`:
- front 31, engine 7, notify 4, console 0;
- `TOTAL restored 42 not equal []`.
- Examples: `test_walk_front.py::FrontSeam.test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED` `9f95dd9234512fda` both sides; `test_criteria_dedupe.py::Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT` `08967ffea170bdfc`; `test_cascade_cancel.py::…test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling` `fa202d8da48376a8`.
- **No restored test differs from its `96a6c051` text.**

**Kept tests the batch edited.**
- `keptdiff.py` finds 11 kept tests whose text changed. Eight changed by additions only:
  - FL +191;
  - LL +54;
  - `test_notice_page` NP +24;
  - WH +29;
  - `THE_LOOP_CLOSES` +17;
  - `…ONE_of_the_four_is_still_REFUSED` +8;
  - `test_route`'s atomicity docstring +5;
  - TPV `test_z…` +18.
- The three that also lost a non-comment line lost it to an equal-or-stronger re-expression:
  - `test_campus_window`: `assertIn("timezone")` → `assertIn("no timezone")`;
  - SECOND_close: `assertEqual(self._resolve(…).status_code, 200)` → `first = self._resolve(…)`, `assertEqual(first.status_code, 200, first.text)`;
  - the instruction witness: the same `read_notices(…).words` read, now under the poisoned renderer.
- **Non-test code in the touched modules** (`nontest.py`) lost only names that the removed tests alone used: `DAY`, the `_sealed_body` helper, `_reference_sites`, and the imports `snapshot_commitment`, `_assert_lawful_threshold`, `_assert_no_free_prose`, `beat`, `mock`/`render_body`/`POISON` in `test_console_notices`. The 761-test control is green, so no kept test lost a name it needs.

## 3 · The sabotage table — before (base `8190d3be`, the deleted tests present) and after (tip `e4b8af5e`)

**The method.** `sab.py run <label> <base|tip> <diff> <modules…>` does the following for each run:
1. asserts porcelain empty;
2. asserts the diff is exactly one `@@` hunk and runs `git apply --check`, then `git apply`;
3. runs `python3 -m unittest -v <modules>` in one process with `SPINE_TEST_WORKER=4571`, removing the container before and after;
4. runs `git apply -R`;
5. asserts the target's sha256 is back to its before-value and porcelain is empty.

Each row below gives the σ, the file, the diff sha16 and the file's sha before → with σ → after. "**deleted**" marks a test this batch removes. "E\*" marks one of the 195 named ids (`4591/estar_ids_195.json`) or the five journeys of doctrine §8.9. All 87 σ applications restored equal (`records with a failed restore: []`).

Of the 33 σ in §3a and §3b:
- **23 come from the groups' ledgers and the door and maker σ tables** (§3b). They span all four shares.
- **10 are my own** (§3a). Each is one hunk in product code, aimed at an assertion that a deleted test made and that no fold carries.

### 3a · My own σ (O1–O10), aimed at the ceilings the fold comments and the doors left unprobed

| σ | before (base `8190d3be`) | after (tip `e4b8af5e`) |
|---|---|---|
| **O1** `O1-unclassified-exemption-unrecorded` — `packages/spine/notify/cascade.py` (diff ab4537398ecedbce; file 67d2ee066a6818b1→f3565b5cd16274cb→67d2ee066a6818b1) | 1 mod, `Ran 14 tests in 0.002s`, `FAILED (failures=1)` — `test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED` (:150) **deleted** | 4 mod, `Ran 42 tests in 64.264s`, `OK` — **nothing red** |
| **O2** `O2-quiet-end-five-minutes-late` — `packages/spine/notify/cascade.py` (diff cc47cdb45a30ca16; file 67d2ee066a6818b1→617414f0d1a9d1dc→67d2ee066a6818b1) | 1 mod, `Ran 14 tests in 0.001s`, `FAILED (failures=1)` — `test_cascade.Cascade.test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held` (:229) **deleted** | 3 mod, `Ran 41 tests in 46.933s`, `OK` — **nothing red** |
| **O3** `O3-duplicate-bounce-loses-identity-triple` — `packages/spine/notify/send.py` (diff 571faa315673ec0d; file 10034e354ba8202a→1e81edb14b4d47f7→10034e354ba8202a) | 1 mod, `Ran 22 tests in 16.422s`, `FAILED (failures=1)` — `test_cascade_cancel.CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN` (:479) **deleted** | 1 mod, `Ran 18 tests in 16.118s`, `OK` — **nothing red** |
| **O4** `O4-identity-return-rewrites-the-row-clock` — `packages/spine/notify/send.py` (diff 133f63cb150ebb1c; file 10034e354ba8202a→181fc5421183eb32→10034e354ba8202a) | 1 mod, `Ran 22 tests in 16.277s`, `FAILED (failures=1)` — `test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL` (:516) **deleted** | 1 mod, `Ran 18 tests in 16.202s`, `OK` — **nothing red** |
| **O5** `O5-queue-shows-merged-cards` — `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql` (diff 60b2ae13031e8381; file 3f09b1490d7938eb→7fe271c8b7447fdc→3f09b1490d7938eb) | 1 mod, `Ran 55 tests in 15.798s`, `FAILED (failures=1)` — `test_console.ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue` (:1213) **deleted** | 4 mod, `Ran 77 tests in 65.881s`, `OK` — **nothing red** |
| **O6** `O6-queue-representative-tiebreak-dropped` — `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql` (diff d2540c45098b280c; file 3f09b1490d7938eb→753e8744312b223a→3f09b1490d7938eb) | 1 mod, `Ran 55 tests in 16.134s`, `FAILED (failures=1)` — `test_console.ConsoleReadPathTest.test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update` (:735) **deleted** | 4 mod, `Ran 77 tests in 66.950s`, `OK` — **nothing red** |
| **O7** `O7-queue-row-takes-representatives-arrival` — `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql` (diff 44c60d7a85fd176c; file 3f09b1490d7938eb→8c9cc051088166f1→3f09b1490d7938eb) | 1 mod, `Ran 55 tests in 15.963s`, `FAILED (failures=1)` — `test_console.ConsoleReadPathTest.test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports` (:2217) **deleted** | 4 mod, `Ran 77 tests in 66.479s`, `OK` — **nothing red** |
| **O8** `O8-empty-report-read-as-shredded` — `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql` (diff 2a1906d272b78b2e; file 3f09b1490d7938eb→5e6e9f403f7209dd→3f09b1490d7938eb) | 1 mod, `Ran 55 tests in 15.924s`, `FAILED (failures=1)` — `test_console.ConsoleReadPathTest.test_an_EMPTY_report_nobody_shredded_is_not_called_shredded` (:1281) **deleted** | 4 mod, `Ran 77 tests in 66.810s`, `OK` — **nothing red** |
| **O9** `O9-queue-sorts-by-report-arrival` — `packages/spine/console/queue.py` (diff 2e9786eed39127fb; file 47af37566cc272cb→a9b8dc15d9277c56→47af37566cc272cb) | 1 mod, `Ran 55 tests in 16.134s`, `FAILED (failures=1)` — `test_console.ConsoleReadPathTest.test_the_queue_sorts_by_the_LAWS_secondary_key` (:1316) **deleted** | 4 mod, `Ran 77 tests in 66.896s`, `OK` — **nothing red** |
| **O10** `O10-a-live-notice-holds-the-resolve-edge` — `packages/spine/verification.py` (diff e67c4a5306e92c32; file 98425a367291d0df→eb7b605c665cc3a1→98425a367291d0df) | 1 mod, `Ran 21 tests in 16.406s`, `FAILED (errors=1)` — `test_verification.Attestation.test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge` (:130) **deleted** | 3 mod, `Ran 41 tests in 65.174s`, `FAILED (failures=1)` — `test_journey_2_operator_accepts.OperatorAccepts.test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT` (:585) E\* |

**The wide sweeps at the tip.** O1–O9 were run a second time over every module that can reach the sabotaged code. For O10, a named E\* refuses at the tip already (journey 2), so it needed no sweep. The sets:
- **O1, O2** (`notify/cascade.py::plan_channels`): 48 modules. They are the whole E\* (the 26 modules of the 195 plus the five journeys, journey 4 included) ∪ every test module whose text names `run_send|resume_send|release_deferred|plan_channels|_drive_queued|beat(|dispatch_notice|notify.send|notify.cascade|/dispatch` (`wide_send.txt`).
- **O3, O4** (`notify/send.py::record_dlr`): 34 modules. They are the whole E\* ∪ every module naming `record_dlr|webhooks/email|webhooks/sms|_DLR_MOVE|EmailEvent` (`wide_dlr.txt`).
- **O5–O9** (the `console.queue` view and `console/queue.py`): 14 modules. They are every module naming `read_queue|console.queue|/api/console/queue|console/queue`, FL and journey 1 among them.

| σ | before (base `8190d3be`) | after (tip `e4b8af5e`) |
|---|---|---|
| **W-O1** `O1-unclassified-exemption-unrecorded` — `packages/spine/notify/cascade.py` (diff ab4537398ecedbce; file 67d2ee066a6818b1→f3565b5cd16274cb→67d2ee066a6818b1) | not run | 48 mod, `Ran 718 tests in 1030.335s`, `OK` — **nothing red** |
| **W-O2** `O2-quiet-end-five-minutes-late` — `packages/spine/notify/cascade.py` (diff cc47cdb45a30ca16; file 67d2ee066a6818b1→617414f0d1a9d1dc→67d2ee066a6818b1) | not run | 48 mod, `Ran 718 tests in 1031.125s`, `OK` — **nothing red** |
| **W-O3** `O3-duplicate-bounce-loses-identity-triple` — `packages/spine/notify/send.py` (diff 571faa315673ec0d; file 10034e354ba8202a→1e81edb14b4d47f7→10034e354ba8202a) | not run | 34 mod, `Ran 559 tests in 675.563s`, `OK` — **nothing red** |
| **W-O4** `O4-identity-return-rewrites-the-row-clock` — `packages/spine/notify/send.py` (diff 133f63cb150ebb1c; file 10034e354ba8202a→181fc5421183eb32→10034e354ba8202a) | not run | 34 mod, `Ran 559 tests in 666.637s`, `OK` — **nothing red** |
| **W-O5** `O5-queue-shows-merged-cards` — `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql` (diff 60b2ae13031e8381; file 3f09b1490d7938eb→7fe271c8b7447fdc→3f09b1490d7938eb) | not run | 14 mod, `Ran 281 tests in 261.381s`, `OK` — **nothing red** |
| **W-O6** `O6-queue-representative-tiebreak-dropped` — `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql` (diff d2540c45098b280c; file 3f09b1490d7938eb→753e8744312b223a→3f09b1490d7938eb) | not run | 14 mod, `Ran 281 tests in 262.450s`, `OK` — **nothing red** |
| **W-O7** `O7-queue-row-takes-representatives-arrival` — `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql` (diff 44c60d7a85fd176c; file 3f09b1490d7938eb→8c9cc051088166f1→3f09b1490d7938eb) | not run | 14 mod, `Ran 281 tests in 262.731s`, `OK` — **nothing red** |
| **W-O8** `O8-empty-report-read-as-shredded` — `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql` (diff 2a1906d272b78b2e; file 3f09b1490d7938eb→5e6e9f403f7209dd→3f09b1490d7938eb) | not run | 14 mod, `Ran 281 tests in 262.081s`, `OK` — **nothing red** |
| **W-O9** `O9-queue-sorts-by-report-arrival` — `packages/spine/console/queue.py` (diff 2e9786eed39127fb; file 47af37566cc272cb→a9b8dc15d9277c56→47af37566cc272cb) | not run | 14 mod, `Ran 281 tests in 262.641s`, `OK` — **nothing red** |

**What each of O1–O9 breaks, in the product's own words:**
- **O1** `notify/cascade.py:161`, `reason = unplaced_reason` → `reason = None`. An unclassified notice still sends at 2:14 AM, but its plan and its `notice.dispatched` seal (`send.py:666-673`, `"reason": pl.reason`) record no reason. That is the "silent exemption" `_UNPLACED`'s own comment forbids ("Each is a recorded fact, never a silent exemption").
- **O2** `cascade.py::_in_quiet_hours`, the window's end read as `…replace(minute=5)`. A routine notice at 08:00–08:04 local is treated as inside quiet hours, and `_next_window_end` then holds it to **the next day's** 08:00. The deleted test's own docstring: "Off-by-one at the boundary is an hour of someone's morning". Here it is a day.
- **O3** `send.py:_DLR_MOVE` loses `("email", "failed", "failed"): "failed"`. Every retried bounce falls to the loud refusal, and the webhook logs WARNING "… is NOT on the record" about a bounce that is on the record. `_DLR_MOVE`'s own comment calls that line "the one line an operator reads to learn a provider is answering about sends we do not have".
- **O4** `record_dlr`'s identity return rewrites `updated_at` before returning. Every ESP retry re-dates the row's clock. That is the deleted test's "the retry rewrote the row's clock".
- **O5** `0038`'s terminal list loses `'merged'`. Merged cards stand in the operator's work queue. The deleted test's docstring: "`merged` being the one this file's own comment calls 'the damper's designed output'", and a mutant dropping just `merged` "survived 0/2" before it existed.
- **O6** `0038`'s `ORDER BY … r.received_at, r.report_id` loses `r.report_id`. Which report represents a card, and with it `content_withheld`, is "whatever the heap happens to yield". The deleted test is probabilistic by its own account ("the measured catch rate was 4/5"). It caught this σ in this run.
- **O7** `0038`'s `min(r.received_at) OVER (PARTITION BY …)` → `r.received_at`. The row reports when the representative arrived, "not when the card started waiting".
- **O8** `0038`'s `content_shredded` gains `OR r.content_text = ''`. An empty report nobody shredded is shown as "a member exercising a right".
- **O9** `console/queue.py`'s `ORDER BY intake_rank, card_created_at, card_id` → `received_at`. The queue sorts by report arrival, not by the law's secondary key. That is the deleted test's "M19, which survived 0/2".
- **O10** `verification.py`: a live notice refuses the resolve edge. It was refused before by the deleted `test_verification…IN_FLIGHT…`, and **after by E\* journey 2** (`:585` `409 != 200`). **Not a weakening.**

### 3b · Ledger and table σ (23), before and after

| σ | before (base `8190d3be`) | after (tip `e4b8af5e`) |
|---|---|---|
| **F1-G1-011** `G1-011-intake_report-d-stage` — `packages/spine/intake/intake.py` (diff f2362fd112f98666; file a824b638ede717a6→148e6e5da6be02c9→a824b638ede717a6) | 1 mod, `Ran 18 tests in 15.239s`, `FAILED (failures=3, errors=5)` — `test_intake.IntakeSliceTest.test_fold_seals_the_chain` (:109) **deleted**; 7 kept non-E\* red (e.g. `test_intake.IntakeSliceTest.test_content_commitment_is_salted_door_f2`) | 2 mod, `Ran 17 tests in 32.179s`, `FAILED (failures=3, errors=5)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:1201) E\*; 7 kept non-E\* red (e.g. `test_intake.IntakeSliceTest.test_content_commitment_is_salted_door_f2`) |
| **F2-S02** `S02-intake-refuses-unverified` — `packages/spine/intake/intake.py` (diff 69f278ce1ace0627; file a824b638ede717a6→9aa888a45bcee468→a824b638ede717a6) | 2 mod, `Ran 78 tests in 32.189s`, `FAILED (failures=4, errors=49)` — `test_intake.IntakeSliceTest.test_unverified_report_still_enters` (:223) **deleted**; `test_damper.DamperTest.test_poison_in_the_queue_never_fails_a_members_report` (:81) **deleted**; `test_damper.DamperTest.test_under_the_limit_admits_straight_through` (:81) **deleted**; `test_damper.DamperTest.test_volume_never_raises_and_never_refuses` (:81) **deleted**; 44 kept non-E\* red (e.g. `test_damper.DamperTest.test_EVERY_HOME_OF_THE_TIER_VOCABULARY_SAYS_THE_SAME_WORDS`) | 4 mod, `Ran 94 tests in 64.838s`, `FAILED (failures=4, errors=59)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:581) E\*; `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:692) E\*; `test_living_loop.LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` (:692) E\*; `test_living_loop.LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (:692) E\*; +1 more E\*; 53 kept non-E\* red (e.g. `test_damper.DamperTest.test_EVERY_HOME_OF_THE_TIER_VOCABULARY_SAYS_THE_SAME_WORDS`) |
| **F3-S03** `S03-damper-damps-under-the-limit` — `packages/spine/intake/damper.py` (diff f19c6446f1a69a9c; file f67931f8ea76d139→1cfa34bb88a2e9f5→f67931f8ea76d139) | 1 mod, `Ran 60 tests in 19.798s`, `FAILED (failures=15)` — `test_damper.DamperTest.test_poison_in_the_queue_never_fails_a_members_report` (:743) **deleted**; `test_damper.DamperTest.test_under_the_limit_admits_straight_through` (:88) **deleted**; 11 kept non-E\* red (e.g. `test_damper.DamperTest.test_a_burst_of_identical_reports_collapses_to_the_queue`) | 3 mod, `Ran 78 tests in 52.966s`, `FAILED (failures=27)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:587) E\*; `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:696) E\*; `test_living_loop.LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` (:696) E\*; `test_living_loop.LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (:696) E\*; +1 more E\*; 20 kept non-E\* red (e.g. `test_damper.DamperTest.test_a_burst_of_identical_reports_collapses_to_the_queue`) |
| **F5-G1-368** `G1-368-_run_pass-d-enter` — `packages/spine/understand/pipeline.py` (diff 846e4e3a96176746; file cd2045df7ef0b831→77d56080b4fd5423→cd2045df7ef0b831) | 1 mod, `Ran 83 tests in 55.629s`, `FAILED (failures=1, errors=42)` — `test_pipeline.DegradedLandingTest.test_a_CLEAN_run_does_not_land_the_card_in_triage` (:2581) **deleted**; 38 kept non-E\* red (e.g. `test_pipeline.DegradedLandingTest.test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS`) | 2 mod, `Ran 102 tests in 74.745s`, `FAILED (failures=4, errors=46)` — `test_living_loop.LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` (:1321) E\*; `test_living_loop.LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (:2500) E\*; `test_living_loop.LivingLoop.test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA` (:1499) E\*; `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:714) E\*; 42 kept non-E\* red (e.g. `test_living_loop.LivingLoop.test_the_ASSEMBLED_MIND_drives_a_BEAT_over_a_REAL_WIRE`) |
| **F6-G2a-078** `G2a-078-understand_and_route-d` — `packages/spine/walk.py` (diff bc6b057f0391281b; file a3a2302da83f292a→430d9036663a21be→a3a2302da83f292a) | 1 mod, `Ran 5 tests in 16.276s`, `FAILED (failures=1)` — `test_walk_front.FrontSeam.test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF` (:282) **deleted** | 2 mod, `Ran 5 tests in 32.070s`, `FAILED (failures=1)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:673) E\* |
| **E1-G2b-279** `G2b-279-dedupe_recipients-c` — `packages/spine/criteria/people.py` (diff 8d7e268721ebeea6; file 2e243784c103a2cf→04988443e4e147e9→2e243784c103a2cf) | 1 mod, `Ran 16 tests in 0.002s`, `FAILED (failures=5)` — `test_criteria_dedupe.Dedupe.test_A_LATER_REASON_INVALIDATES_THE_DEDUPED_SET` (:181) **deleted**; `test_criteria_dedupe.Dedupe.test_DEDUPE_PUTS_THE_PEOPLE_ON_THE_AUDIENCE_AND_KEEPS_THE_REASONS` (:138) **deleted**; 3 kept non-E\* red (e.g. `test_criteria_dedupe.Dedupe.test_A_CASE_SKEWED_MEMBER_REF_IS_A_NAMED_PHANTOM`) | 2 mod, `Ran 15 tests in 16.322s`, `FAILED (failures=4)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:704) E\*; 3 kept non-E\* red (e.g. `test_criteria_dedupe.Dedupe.test_A_CASE_SKEWED_MEMBER_REF_IS_A_NAMED_PHANTOM`) |
| **E3-G5-034** `G5-034-fold_staging-c` — `packages/spine/store/fold.py` (diff 471c7f65b1b35229; file ede317e4306685c7→091ff5a8166c2ad6→ede317e4306685c7) | 1 mod, `Ran 2 tests in 15.431s`, `FAILED (failures=2)` — `test_proof_chain.ProofChain.test_THE_WALK_FOLDS_INTO_A_CHAIN_THAT_RECOMPUTES` (:185) **deleted**; 1 kept non-E\* red (e.g. `test_proof_chain.ProofChain.test_A_MULTI_EVENT_TRANSACTION_FOLDS_THE_SAME_CHAIN_EVERY_TIME`) | 2 mod, `Ran 23 tests in 39.892s`, `FAILED (failures=22)` — `test_third_party_verifier.TheStandaloneVerifier.test_a_LONGER_signed_imprint_holding_the_digest_is_REFUSED_on_the_ESS_path` (:339) E\*; `test_third_party_verifier.TheStandaloneVerifier.test_a_MALFORMED_row_beside_a_good_one_is_NAMED_and_the_verdict_is_the_good_ones` (:536) E\*; `test_third_party_verifier.TheStandaloneVerifier.test_a_MALFORMED_row_of_EVERY_class_is_NAMED_and_both_verifiers_AGREE` (:563) E\*; `test_third_party_verifier.TheStandaloneVerifier.test_a_MERKLE_tamper_is_refused_by_name` (:238) E\*; +13 more E\*; 2 kept non-E\* red (e.g. `test_proof_chain.ProofChain.test_A_MULTI_EVENT_TRANSACTION_FOLDS_THE_SAME_CHAIN_EVERY_TIME`) |
| **E4-G3b-115** `G3b-115-expire_due_notices-a` — `packages/spine/notify/lifecycle.py` (diff a24df7eb4d818e56; file 17caee40a7731f1b→27cd0e3442944917→17caee40a7731f1b) | 1 mod, `Ran 3 tests in 15.652s`, `FAILED (failures=2)` — `test_q34_q35.Q34Q35.test_the_sweeper_LEAVES_a_notice_whose_clock_has_NOT_passed` (:196) **deleted**; 1 kept non-E\* red (e.g. `test_q34_q35.Q34Q35.test_the_SWEEPER_expires_a_notice_on_the_human_set_clock`) | 2 mod, `Ran 22 tests in 45.855s`, `FAILED (failures=3)` — `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:974) E\*; `test_living_loop.LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` (:1396) E\*; 1 kept non-E\* red (e.g. `test_q34_q35.Q34Q35.test_the_SWEEPER_expires_a_notice_on_the_human_set_clock`) |
| **E5-G3a-C27** `G3a-C27-record_approval-c` — `packages/spine/notify/compose.py` (diff 3550d4063445b75d; file 0166ab18ec259534→db830690dab9b6bf→0166ab18ec259534) | 1 mod, `Ran 24 tests in 31.501s`, `FAILED (failures=2, errors=1)` — `test_notify_compose.Composition.test_AN_APPROVAL_BINDS_THE_CURRENT_ASSESSMENT_NOT_A_STALE_ONE` (:521) **deleted**; `test_notify_compose.Composition.test_COMPOSITION_BINDS_THE_SEALED_SNAPSHOT` (:793) **deleted**; 1 kept non-E\* red (e.g. `test_notify_compose.Composition.test_an_APPROVE_racing_a_REJECT_on_one_draft_does_not_DEADLOCK`) | 2 mod, `Ran 22 tests in 47.571s`, `FAILED (failures=1, errors=1)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:828) E\*; 1 kept non-E\* red (e.g. `test_notify_compose.Composition.test_an_APPROVE_racing_a_REJECT_on_one_draft_does_not_DEADLOCK`) |
| **E6-G2a-042** `G2a-042-commit_action-e` — `packages/spine/route/apply.py` (diff b111a5292c5684b5; file 0bfd1c908fae178e→bd84daeac58d6cc8→0bfd1c908fae178e) | 1 mod, `Ran 30 tests in 46.766s`, `FAILED (failures=1)` — `test_route.RouteSealAndStateTest.test_the_card_MOVE_and_its_EVENT_are_atomic` (:625) **deleted** | 2 mod, `Ran 54 tests in 66.954s`, `FAILED (failures=3, errors=1)` — `test_console_holds.Holds.test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing` (:1164) E\*; `test_console_holds.Holds.test_THE_LOOP_CLOSES` (:743) E\*; `test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` (:837) E\*; `test_console_holds.Holds.test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED` (:870) E\* |
| **E7-G6a-S51** `G6a-S51-0005-SEED-expands-missing` — `db/migrations/0005_releases.sql` (diff 5ac46365229877e7; file af116937959cdf5b→f4d6a7291c21a6ea→af116937959cdf5b) | 1 mod, `Ran 24 tests in 15.187s`, `FAILED (failures=1)` — `test_graph_release.GraphReleaseTest.test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology` (:813) **deleted** | 2 mod, `Ran 23 tests in 31.911s`, `FAILED (failures=1)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:563) E\* |
| **N1-G3b-009** `G3b-009-CASCADE_ORDER-c` — `packages/spine/notify/cascade.py` (diff 0bbd8f32de313874; file 67d2ee066a6818b1→9f6292fe502cef7d→67d2ee066a6818b1) | 2 mod, `Ran 26 tests in 15.778s`, `FAILED (failures=9)` — `test_cascade.Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback` (:100) **deleted**; `test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED` (:146) **deleted**; `test_cascade.Cascade.test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held` (:229) **deleted**; 6 kept non-E\* red (e.g. `test_cascade.Cascade.test_ELEVATED_overrides_BY_RULING_and_carries_no_uncertainty`) | 3 mod, `Ran 41 tests in 46.636s`, `FAILED (failures=7)` — `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:942) E\*; 6 kept non-E\* red (e.g. `test_cascade.Cascade.test_ELEVATED_overrides_BY_RULING_and_carries_no_uncertainty`) |
| **N2-G3b-012** `G3b-012-PARALLEL-c` — `packages/spine/notify/cascade.py` (diff bd14cb1b76c54754; file 67d2ee066a6818b1→99a9c6ed41e8b29a→67d2ee066a6818b1) | 2 mod, `Ran 26 tests in 15.621s`, `FAILED (failures=5, errors=1)` — `test_cascade.Cascade.test_an_URGENT_notice_is_NEVER_blocked_by_the_missing_timezone` (:139) **deleted**; 5 kept non-E\* red (e.g. `test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window`) | 3 mod, `Ran 39 tests in 34.999s`, `FAILED (failures=5, errors=2)` — `test_notice_page.NoticePage.test_the_MX_ANSWER_does_NOT_RE_OPEN_the_window` (:756) E\*; `test_notice_page.NoticePage.test_an_EMAIL_row_at_DISPATCHED_is_INSIDE_the_window_TOO` (:726) E\*; 5 kept non-E\* red (e.g. `test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window`) |
| **N3-G3b-063** `G3b-063-_DLR_MOVE-c` — `packages/spine/notify/send.py` (diff f6e808bb74c78a1c; file 10034e354ba8202a→3799bc8b7596bc4b→10034e354ba8202a) | 2 mod, `Ran 34 tests in 32.573s`, `FAILED (failures=2, errors=7)` — `test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL` (:496) **deleted**; `test_cascade_cancel.CascadeCancel.test_an_MX_ACCEPT_moves_the_email_row_UP_ONE_RUNG_NEVER_TWO` (:292) **deleted**; `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_carries_an_MX_accept_to_the_record` (:572) **deleted**; `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY` (:572) E\*; 5 kept non-E\* red (e.g. `test_cascade_cancel.CascadeCancel.test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal`) | 2 mod, `Ran 29 tests in 32.819s`, `FAILED (failures=2, errors=4)` — `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY` (:496) E\*; 5 kept non-E\* red (e.g. `test_cascade_cancel.CascadeCancel.test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal`) |
| **N4-G3b-065** `G3b-065-record_dlr-a` — `packages/spine/notify/send.py` (diff 491585e25e3adf1a; file 10034e354ba8202a→5000d0fd056719cb→10034e354ba8202a) | 1 mod, `Ran 22 tests in 16.850s`, `FAILED (failures=5)` — `test_cascade_cancel.CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN` (:483) **deleted**; `test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL` (:508) **deleted**; `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY` (:757) E\*; 2 kept non-E\* red (e.g. `test_cascade_cancel.CascadeCancel.test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal`) | 1 mod, `Ran 18 tests in 16.036s`, `FAILED (failures=3)` — `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY` (:701) E\*; 2 kept non-E\* red (e.g. `test_cascade_cancel.CascadeCancel.test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal`) |
| **N5-G3b-050** `G3b-050-_drive_queued-c3` — `packages/spine/notify/send.py` (diff b665a04579879dfb; file 10034e354ba8202a→10b9da5ced777519→10034e354ba8202a) | 2 mod, `Ran 21 tests in 31.376s`, `FAILED (failures=4)` — `test_send_deferral.Deferral.test_the_WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED` (:154) **deleted**; 3 kept non-E\* red (e.g. `test_cascade_wire.CascadeWire.test_ROUTINE_by_day_sends_SMS_now_and_holds_EMAIL_for_the_window`) | 3 mod, `Ran 37 tests in 62.672s`, `FAILED (failures=5)` — `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:965) E\*; `test_living_loop.LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` (:1439) E\*; 3 kept non-E\* red (e.g. `test_cascade_wire.CascadeWire.test_ROUTINE_by_day_sends_SMS_now_and_holds_EMAIL_for_the_window`) |
| **C1-G4a-140** `G4a-140` — `packages/spine/console/escalation_read.py` (diff 655138e699406e60; file a4c478db42eb499e→3ebaaf1a9d576e5f→a4c478db42eb499e) | 1 mod, `Ran 20 tests in 16.361s`, `FAILED (failures=1)` — `test_console_escalations.Escalations.test_HIGH_NEED_sorts_FIRST_the_loud_ones_the_seat_meets_first` (:316) **deleted** | 3 mod, `Ran 37 tests in 61.992s`, `FAILED (failures=2)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:991) E\*; `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:849) E\* |
| **C2-G4a-169** `G4a-169` — `packages/spine/console/notice_read.py` (diff 26766fadf5ff8893; file 59284c802db19957→9995a5242d01d2a7→59284c802db19957) | 1 mod, `Ran 16 tests in 16.233s`, `FAILED (errors=5)` — `test_console_notices.ConsoleNoticesTest.test_a_DRAFT_notice_names_no_approver` (:246) **deleted**; `test_console_notices.ConsoleNoticesTest.test_an_UNSIGNED_notice_reads_its_OWN_COLUMNS_and_says_so` (:390) **deleted**; `test_console_notices.ConsoleNoticesTest.test_the_read_NEVER_RE_RENDERS_a_notice_that_was_SIGNED` (:372) **deleted**; 2 kept non-E\* red (e.g. `test_console_notices.ConsoleNoticesTest.test_an_UNWORDABLE_draft_carries_the_RAISERS_OWN_SENTENCE`) | 3 mod, `Ran 25 tests in 47.698s`, `FAILED (errors=5)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:789) E\*; `test_console_instruction.InstructionRoute.test_a_SIGNED_notices_words_CANNOT_BE_RETYPED` (:385) E\*; 3 kept non-E\* red (e.g. `test_console_instruction.InstructionRoute.test_a_NAMED_HUMAN_types_the_line_and_the_READ_shows_it`) |
| **C4-G4a-149** `G4a-149` — `packages/spine/console/holds.py` (diff a9c7a0f830ae35d9; file ddc86656ded12363→423c12a09fd8951d→ddc86656ded12363) | 1 mod, `Ran 27 tests in 19.470s`, `FAILED (failures=4)` — `test_console_holds.Holds.test_the_read_reports_ALL_FOUR_holds` (:390) **deleted**; `test_console_holds.Holds.test_ONE_of_TWO_notices_on_a_slot_serves_the_audience_and_clause_3_STILL_HOLDS` (:642) E\*; `test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` (:844) E\*; `test_console_holds.Holds.test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO` (:484) E\* | 1 mod, `Ran 25 tests in 20.058s`, `FAILED (failures=4)` — `test_console_holds.Holds.test_ONE_of_TWO_notices_on_a_slot_serves_the_audience_and_clause_3_STILL_HOLDS` (:607) E\*; `test_console_holds.Holds.test_THE_LOOP_CLOSES` (:733) E\*; `test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` (:826) E\*; `test_console_holds.Holds.test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO` (:449) E\* |
| **C6-R293** `D-PENDING-R293-approve-preread-draft-only` — `packages/spine/api/console_api.py` (diff 043977fe513a5dce; file b01c696035454eda→63b3404c1d177dc6→b01c696035454eda) | 1 mod, `Ran 12 tests in 16.404s`, `FAILED (failures=2)` — `test_console_approve.ApproveRoute.test_a_PENDING_APPROVAL_notice_IS_approvable` (:278) **deleted**; `test_console_approve.ApproveRoute.test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS` (:265) E\* | 2 mod, `Ran 25 tests in 32.690s`, `FAILED (failures=5)` — `test_console_approve.ApproveRoute.test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS` (:265) E\*; `test_console_reject.RejectRoute.test_a_FLOWN_notice_can_NEVER_be_refused_the_widening_STOPS_at_approved` (:347) E\*; `test_console_reject.RejectRoute.test_a_REFUSAL_AGAINST_A_MOVED_NOTICE_is_REFUSED_by_the_CAS` (:528) E\*; `test_console_reject.RejectRoute.test_a_REFUSED_notice_can_NEVER_FLY_all_three_doors` (:481) E\*; +1 more E\* |
| **C7-R302p** `F-D4-R302-notice_tasks-key` — `packages/spine/escalation.py` (diff b84ab6f1529873fd; file bf65735495c78ae7→b799e8ee4d57e409→bf65735495c78ae7) | 1 mod, `Ran 23 tests in 16.196s`, `FAILED (failures=1, errors=2)` — `test_stale_clock.StaleClock.test_the_beat_carries_the_clock` (:619) **deleted**; 2 kept non-E\* red (e.g. `test_stale_clock.StaleClock.test_a_draft_older_than_its_clock_FORCES_a_visible_escalation`) | 2 mod, `Ran 41 tests in 45.502s`, `FAILED (failures=1, errors=2)` — `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:760) E\*; 2 kept non-E\* red (e.g. `test_stale_clock.StaleClock.test_a_draft_older_than_its_clock_FORCES_a_visible_escalation`) |
| **N6-D4565-D** `D4565-D-drive-filter-5min-late` — `packages/spine/notify/send.py` (diff 2d0e0f30cf460495; file 10034e354ba8202a→58c7d432f9b38247→10034e354ba8202a) | 1 mod, `Ran 9 tests in 15.528s`, `FAILED (failures=2)` — `test_send_deferral.Deferral.test_a_row_whose_clock_HAS_passed_is_SENT` (:172) **deleted**; 1 kept non-E\* red (e.g. `test_send_deferral.Deferral.test_A_HELD_ROW_IS_RELEASED_and_is_NOT_STRANDED_FOREVER`) | 2 mod, `Ran 26 tests in 46.793s`, `FAILED (failures=2)` — `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (:974) E\*; 1 kept non-E\* red (e.g. `test_send_deferral.Deferral.test_A_HELD_ROW_IS_RELEASED_and_is_NOT_STRANDED_FOREVER`) |
| **N7-G3b-011** `G3b-011-_UNPLACED-c` — `packages/spine/notify/cascade.py` (diff 5a97c3855bbd8ced; file 67d2ee066a6818b1→8d607d65ffbf9e34→67d2ee066a6818b1) | 1 mod, `Ran 14 tests in 0.002s`, `FAILED (failures=1)` — `test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED` (:146) **deleted** | 2 mod, `Ran 11 tests in 16.047s`, `FAILED (errors=1)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:857) E\* |

**§3b's result.** Every one of the 23 ledger and table σ reddens at least one deleted test at the base, and is refused at the tip by at least one named E\* test. Most are refused on the same property, and every fold's E is red.
- They span all four shares. By script over the records: at the base they redden **32 of the 67 removed Python tests** by name, among them **18 of the 28 folds** that survive the cures. The six teeth σ of §4 take the fold count to 20.
- **None of the 23 is a weakening.** The doors' measurements on these σ reproduce at the combined tip.

## 4 · The folds' teeth on the combined tip

**The surviving set, derived from the tip's diff.** The makers counted 42 folds: 4554 14, 4555 6, 4557 12, 4556 10. The cures restored 14 of the folded tests:
- 4575 and 4615: front `all_eight`, `NON_STREAMING`, `U5_IS_NEVER_ASKED`, `SKIPPED_U5` and `CLEANLY` (5);
- 4574: engine rows 20, 21, 23, 24 and 25 (5);
- 4573: notify #3, #7, #10 and #17 (4).

So **28 folds survive**: front 1 (ROUTING_SEAL), engine 7 (rows 18, 19, 22, 26, 27, 28, 29), notify 10, console 10 (the table in §2). No cure removed a fold's assertion from its E. Every assertion added to an E\* test is still there, with the cures' comment-only lines beside it (`keptdiff.py`: the eight E\* tests changed by additions only).

**The receiving E\* modules at the tip, no σ:** FL, LL, `test_console_holds`, `test_third_party_verifier`, `test_notice_page`, `test_console_instruction`, `test_console_escalations` (the second-close test) and `test_cascade_cancel` (WH). Result: `Ran 132 tests in 166.490s` / `OK`, rc 0 (`CTRL-tip-folds`).

**Six moved assertions sabotaged by σ of my own.** None is a maker's or a door's σ. Each was run at the base, against the pre-fold E and the deleted test, and at the tip, against the receiving E:

| σ | before (base `8190d3be`) | after (tip `e4b8af5e`) |
|---|---|---|
| **T1** `T1-resolve-seal-names-the-operator-as-the-person` — `packages/spine/notify/restore_reach.py` (diff a506538674e84f62; file 4ef90e03b084ae82→7c785c01084b0e47→4ef90e03b084ae82) | 2 mod, `Ran 2 tests in 15.288s`, `FAILED (failures=1)` — `test_console_escalations.Escalations.test_the_RESOLVE_route_CLOSES_the_task_and_the_SEAL_NAMES_THE_HUMAN` (:806) **deleted** | 1 mod, `Ran 1 test in 15.693s`, `FAILED (failures=1)` — `test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person` (:809) E\* |
| **T2** `T2-task-row-resolver-upper-cased` — `packages/spine/notify/restore_reach.py` (diff ccd26a94edabdf3c; file 4ef90e03b084ae82→376bf8ca2f1b492b→4ef90e03b084ae82) | 3 mod, `Ran 3 tests in 32.810s`, `FAILED (failures=2)` — `test_console_escalations.Escalations.test_a_RESOLVED_task_DROPS_OUT_of_the_open_queue` (:354) **deleted**; `test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person` (:920) E\* | 2 mod, `Ran 2 tests in 31.396s`, `FAILED (failures=2)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:1036) E\*; `test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person` (:789) E\* |
| **T3** `T3-unsigned-read-carries-an-empty-refusal` — `packages/spine/console/notice_read.py` (diff dd09ebe5c7b961ee; file 59284c802db19957→f093ce51c575da41→59284c802db19957) | 3 mod, `Ran 3 tests in 32.726s`, `FAILED (failures=1)` — `test_console_notices.ConsoleNoticesTest.test_an_UNSIGNED_notice_reads_its_OWN_COLUMNS_and_says_so` (:396) **deleted** | 1 mod, `Ran 1 test in 15.873s`, `FAILED (failures=1)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:805) E\* |
| **T4** `T4-unserved-hold-index-off-by-one` — `packages/spine/console/holds.py` (diff b72dd53f929f1654; file ddc86656ded12363→c637d3b3ccbbf0da→ddc86656ded12363) | 2 mod, `Ran 2 tests in 15.714s`, `FAILED (failures=1)` — `test_console_holds.Holds.test_the_read_reports_ALL_FOUR_holds` (:388) **deleted** | 1 mod, `Ran 1 test in 15.441s`, `FAILED (failures=1)` — `test_console_holds.Holds.test_THE_LOOP_CLOSES` (:731) E\* |
| **T5** `T5-routing-seal-names-the-card-not-the-run` — `packages/spine/route/apply.py` (diff aca7be72bf17d9c1; file 0bfd1c908fae178e→8dfd515c9b48b97e→0bfd1c908fae178e) | 2 mod, `Ran 2 tests in 32.398s`, `FAILED (failures=1)` — `test_walk_front.FrontSeam.test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF` (:288) **deleted** | 2 mod, `Ran 5 tests in 32.198s`, `FAILED (failures=1)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:673) E\* |
| **T6** `T6-escalates_to-loses-its-expands-law` — `db/migrations/0005_releases.sql` (diff 5226e52da63fece2; file af116937959cdf5b→f373c62dc8053fb3→af116937959cdf5b) | 2 mod, `Ran 2 tests in 31.626s`, `FAILED (failures=1, errors=1)` — `test_graph_release.GraphReleaseTest.test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology` (:813) **deleted**; `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:609) E\* | 2 mod, `Ran 23 tests in 31.238s`, `FAILED (failures=1)` — `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (:563) E\* |

- **T1** (restore_reach seal names the operator as `member_ref`). The tip's SECOND_close goes red at `:809`, the folded `staged["member_ref"]` line. At the base only the deleted `RESOLVE_route` test is red; the pre-fold SECOND_close is green.
- **T2** (the task row's `resolved_by` upper-cased). The tip goes red at FL `:1036` (the folded ⑧ row read) and at SECOND_close `:789`. At the base the deleted RESOLVED_task and the pre-fold SECOND_close (`:920`) were already red.
- **T3** (the unsigned read carries `refusal=""`). The tip goes red at FL `:805` (the folded `words.refusal is None`). At the base only the deleted UNSIGNED test is red; the pre-fold FL is green.
- **T4** (unserved hold index off by one). The tip goes red at `THE_LOOP_CLOSES` `:731` (the folded `unserved` line). At the base only the deleted ALL_FOUR is red.
- **T5** (the Assignment seal's `issue_class_run` = the card's id). The tip goes red at FL `:673` (the folded U2-run join). At the base only the deleted ROUTING_SEAL is red; the pre-fold FL is green.
- **T6** (`escalates_to` loses its `expands` law in `0005`). The tip goes red at FL `:563` (the folded ⓪). At the base the pre-fold FL already errored at `:609`, the engine's own refusal.
- **All six receiving E\* tests go red on the moved assertion.** For T1, T3, T4 and T5 the pre-fold E was green at the base, so the fold is the catch. T2 and T6 were already caught before the fold: T2 by the pre-fold SECOND_close at `:920`, and T6 by FL at `:609`.

## 5 · The oracle's shape

- **`evals/statespec_shards.py` by import, its `main` not run.** `discover()` → `partition(m, 6)` → `check_complete`, at both refs, cwd the worktree:
  - base `8190d3be`: `modules 131 shards [22, 22, 22, 22, 22, 21] check_complete [] sha16 dd358294f2669b6d`;
  - tip `e4b8af5e`: `modules 131 shards [22, 22, 22, 22, 22, 21] check_complete [] sha16 dd358294f2669b6d`.
- **The module set is unchanged at 131, not the brief's 129.** Main gained `test_journey_4_maintainer_recovers` and `test_rls_probe` after `96a6c051` (A2).
- **The membership moves by one swap.** `diff part_base.txt part_tip.txt` shows `test_console` shard 4 → 5 and `test_damper` shard 5 → 4. `partition` seeds HEAVY modules by file size, and `test_console` lost 231 lines. Nothing is dropped or doubled.
- **No module is emptied.** The smallest after are `test_proof_chain` 1 and `test_proof_merkle` 1 (`removed.py`).
- **The ledger.** `python3 -m unittest packages.spine.tests.test_capability_ledger` at the tip → `Ran 3 tests in 0.600s` / `OK`, rc 0.
  - None of the 67 removed names appears in `exchange/CAPABILITY_LEDGER.md` (script: `deleted names appearing in CAPABILITY_LEDGER.md: []`).
  - Outside the tests, the only file citing a removed name is `evals/records/door-the-reason-guard-the-removal-2026-08-31.md`, which is append-only history.
- **`python3 tools/archmap.py --check`** at the tip → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.
- **`python3 evals/check_landing.py --base origin/main --head HEAD`** in my tip worktree, its own subprocess, exit status read directly. After `git fetch -q origin` (rc 0), `origin/main` = `9a14322d67d750934fd1e51f11cf2ff012a0a040`. The result is **exit 1**: `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD`.
  - Main moved four commits past the cut base (`c90892ef`, `a74d1dca`, `20fc6126`, `9a14322d`). They touch `worker.py`, `test_worker_seams.py`, `CAPABILITY_LEDGER.md`, `HANDOFF_LOG.md` and two evidence files.
  - `git merge-tree --write-tree origin/main e4b8af5e` conflicts only in `session/HANDOFF_LOG.md`, the log line, by construction (A3).
  - Against the cut base, `--base 8190d3be… --head HEAD` → **exit 0**: `11 commit(s) 58 path(s)`; `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; append-only ✓ (`fix_plan.md untouched`, `session/HANDOFF_LOG.md +2 -0`); trailers ✓ (11 commits); digests ✓; `person-data: ✓ clean over 5257 added line(s) in 37 file(s)`; `check_landing: ✓ all five checks clean`.

## 6 · The share doors read, and read together

- **Front: 4566 REFUSED; 4586 REFUSED, then SAFE on `d24cbdb7`.** All three BLOCKING findings are cured by restoration: 4566 B1/B2 and 4586 B1 (§2 shows all 31 front restorations byte-equal).
  - The advisories that bear on power are 4566 A1 (G3a and G5 silence taken as met) and A2 (the lawful-path controls).
  - The front's remaining 7 deletions all reproduce as refused by E\* at the tip (§3b: F1, F2, F3, F5, F6).
- **Engine: 4569 REFUSED; 4582 SAFE, then SAFE on `b7bc2e7f`.** 4569 B1/B2 and 4582 A1 are cured by restoration.
  - Still standing: 4569 "Could not verify" row 12 (`test_freeze…ON_CONFLICT_DO_NOTHING…`, a two-layer guard no one-hunk σ reaches) and A6 (row 10's G3a condition a hedge).
- **Notify: 4565 REFUSED; 4576 SAFE.** 4565 B1–B3 and A4/A5 are cured.
  - Standing: 4565 A8 and 4576 "Could not verify". Both name as **unprobed** the ceilings the fold comments themselves concede: the reason texts ("staggered", the immediate leg's `None`, FL's "unclassified"), the 08:01 boundary, the `queued` state after a resume, the retried row's unchanged clock, and a duplicate bounce's log silence.
- **Console: 4570 SAFE.** A1: the six `ConsoleReadPathTest` deletions are not "nothing caught". Its one gross σ (`LIMIT 0`) was refused at the tip by kept tests and by journey 1.
  - Doctrine §8.9 then recorded the six as "DELETE naming journey 1".
  - 4570's A1 ends "The same question may apply to the other shares' 'nothing caught' rows. I did not look."; its "Could not verify" includes "Targeted σ for each deleted `ConsoleReadPathTest` property".
- **Taken together, these advisories do amount to a weakening, and it is measured here.** The shape repeats across three shares:
  - a deletion decided on σ sets that never cut the deleted test's own assertion class (4566 B2's shape);
  - "carried" was read from one σ that a journey or E\* refuses (the LIMIT-0 σ; σ 009/011/065);
  - the conceding `ponytail:` lines themselves say what is no longer witnessed.
- **The measured result.** My O1–O4 (notify) and O5–O9 (console) are exactly those unprobed properties, each one hunk. Each is refused at the base only by the deleted test, and at the tip by nothing in any module that can reach it (§3a). The paired-test instance the brief asks about is **WH**, which carries the two folds `test_a_DUPLICATE_BOUNCE…` and `test_a_REPEATED_delivery_event…` on σ 065.
  - WH witnesses only the seal-count half both shared.
  - Each deleted test also carried one more assertion: the log silence, and the row's clock. Each was that assertion's only witness (O3, O4).
- **One advisory pair is not a weakening:** 4569 A2 and 4582 A1 (dedupe shapes carried only by non-E\* siblings). The cure restored rows 20, 21 and 23–25 (§2).

## 7 · The walls

- **Fictional data only.** `check_landing`'s person-data check is clean over 5,257 added lines, the records included. My σ diffs carry no data. This report quotes no key and no person-data. Fixture ids in failure messages are the tests' own generated UUIDs, and a few appear truncated in §3's cells.
- **No sealed path.** The diff touches none: `check_landing` sealed ✓. The 21 σ target files were checked against `tools/session.py`'s `SEALED` (12 paths) by import: `sealed among them: []`. `prompts.py`, `statespec_shards.py` and `check_pins.py` were never touched, even uncommitted.
- **Nothing walled was opened.** Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault.
  - My repository-wide searches were `git grep` scoped to `packages/spine/tests`, `packages/spine/notify|console|*.py`, `db/migrations`, `db/apply_harness.py` and `evals/*.py`, or carried the wall exclusions.
  - `THE_HANDOFF.md` and `TESTING_DOCTRINE.md` were read by `git show` into my scratch.
- **The container** `spine-intake-test-pg-4571` was removed: `docker ps -a … | grep -c` → `0`. I touched no other worker's container.
- **Both throwaway worktrees were removed:** `git worktree remove` rc 0 twice, and `worktree list | grep -c 4571` → `0`. Before removal both read `porcelain 0` at their pinned heads.
- **Not done:** no push, no merge, no PR, no freeze or stamp, no `land.sh`, no `boot.sh`, no full oracle.
- **A slip, disclosed.** The command that launched my 39-module control began `cd /tmp 2>/dev/null;` (the §3.20 shape). It ran with absolute paths, touched no repository, and wrote no record.

## FINDINGS (each is a sabotage refused before the batch and by nothing after it)

1. **O1** — an unclassified notice's exemption goes unrecorded (`notify/cascade.py:161`, `reason = unplaced_reason` → `reason = None`).
   - Before: refused only by the deleted `test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED` (`:150`).
   - After: nothing red in 48 modules, 718 tests.
2. **O2** — 08:00–08:04 local is treated as quiet hours and held to the next day (`cascade.py::_in_quiet_hours`, the end read `…replace(minute=5)`).
   - Before: refused only by the deleted `…test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held` (`:229`).
   - After: nothing red in 48 modules, 718 tests.
3. **O3** — a retried bounce logs a false "NOT on the record" warning (`notify/send.py`, `_DLR_MOVE` loses `("email","failed","failed")`).
   - Before: refused only by the deleted `test_cascade_cancel…test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN` (`:479`).
   - After: nothing red in 34 modules, 559 tests.
4. **O4** — an ESP retry re-dates the row's clock (`record_dlr`'s identity return writes `updated_at = now()`).
   - Before: refused only by the deleted `…test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL` (`:516`).
   - After: nothing red in 34 modules, 559 tests.
5. **O5** — merged cards stand in the operator's work queue (`0038`'s terminal list loses `'merged'`).
   - Before: refused only by the deleted `test_console.ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue` (`:1213`).
   - After: nothing red in 14 modules, 281 tests.
6. **O6** — the queue's representative report loses its tiebreak (`0038`'s `ORDER BY … r.report_id` dropped).
   - Before: refused only by the deleted `…test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update` (`:735`).
   - After: nothing red in 14 modules, 281 tests.
7. **O7** — the queue row reports the representative's arrival, not the card's longest wait (`0038`'s `min(r.received_at) OVER (…)` → `r.received_at`).
   - Before: refused only by the deleted `…test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports` (`:2217`).
   - After: nothing red in 14 modules, 281 tests.
8. **O8** — an empty report nobody shredded is shown as shredded (`0038`'s `content_shredded` gains `OR r.content_text = ''`).
   - Before: refused only by the deleted `…test_an_EMPTY_report_nobody_shredded_is_not_called_shredded` (`:1281`).
   - After: nothing red in 14 modules, 281 tests.
9. **O9** — the operator queue sorts by report arrival, not the law's secondary key (`console/queue.py` `ORDER BY intake_rank, received_at, card_id`).
   - Before: refused only by the deleted `…test_the_queue_sorts_by_the_LAWS_secondary_key` (`:1316`).
   - After: nothing red in 14 modules, 281 tests.

## BLOCKING

**B1. The combined batch weakens the suite's power to refuse. Nine one-hunk product sabotages that the suite refused before the batch are refused by nothing after it** (FINDINGS 1–9; §3a's two tables carry every run line, and each σ was restored sha-equal).
- Four are in the notify share. Each is refused before only by a test the batch folds "comment only": #2, #4, #13 and #15 of maker 4554's table.
- Five are in the console share. Each is refused before only by one of the `ConsoleReadPathTest` tests the batch deletes as "nothing caught": maker 4556's #10–#15. Doctrine §8.9 re-labels these "DELETE naming journey 1", on the evidence of door 4570's single `LIMIT 0` σ.
- Every one of the nine properties is named in the batch's own bytes as no longer carried, or in a door's report as never probed:
  - the `ponytail:` lines at `test_full_loop_rehearsal.py:854-855`, `test_living_loop.py:937-939` and `test_cascade_cancel.py:683-685` (the retried row's clock) and `:699-700` (the duplicate bounce's log silence) say so in terms: "met no σ and is not carried; a σ that … E\* green, brings it back";
  - door 4565's A8 and door 4576's "Could not verify" list them as unprobed;
  - door 4570's A1 and its "Could not verify" name the targeted σ for each `ConsoleReadPathTest` property as not run.

**What the tip's E\* sees, and what journey 1 does not.** Each σ leaves every E\* test in its reach green, and every kept test in its reach green too. For the five queue σ, journey 1 (§8.9's named E) and the 16 kept `test_console` tests that refused door 4570's `LIMIT 0` are all green (`W-O5`…`W-O9`). So §8.9's "DELETE naming journey 1" holds for the gross σ only, and for none of the five properties these σ break.

**The stakes, from the product's own sentences** (§3a):
- a silent exemption on the sealed record (O1);
- a routine notice held a whole day for arriving at 08:01 (O2);
- the operator's one "provider is answering about a send we do not have" line flooded by every SNS retry (O3);
- the row's clock re-dated by every retry (O4);
- merged cards filling the work queue under a flood (O5);
- the representative, and with it the withholding flag, left to heap order (O6);
- the wrong waiting time (O7);
- an empty report shown as a member's erasure (O8);
- the queue in the wrong order (O9).

**The cure is not mine to make**, and I commission none. The options are the brief's own shapes:
- restore the nine tests byte-equal from `8190d3be` (they are unchanged since `96a6c051`: #2, #4, #13, #15 and five of the six `ConsoleReadPathTest`), and re-prove them red under O1–O9;
- or move each missing assertion into an E\* test red-first under its σ;
- or a doctrine reading by the hand (or the founder) that such a σ confers no signal. Today's text reads the other way: §1 S2 and the docket's "a test some one-hunk σ reddens with every E\* green has signal and is KEEP, whoever wrote the σ", as door 4586 quotes it.

The sixth `ConsoleReadPathTest`, `test_the_queue_is_NOT_EMPTY…`, is covered: door 4570's `LIMIT 0` is refused at the tip by kept tests and by journey 1. I did not re-drive it (Could not verify).

## Advisory

- **A1. The brief's unit description is one commit short.**
  - The tip holds ten source cherry-picks, not nine. `f286262a` is maker 4615's `d24cbdb7` (door 4586 B1's cure: four front tests restored). The brief's list and its report list do not name it; the records commit does carry `MAKER-4615.md`.
  - The front share's removal count is therefore 7, not the 11 that follows from the brief's list.
- **A2. The module set is 131, not 129.** It is the same at base and tip (`sha16 dd358294f2669b6d`). Main added journey 4 and `test_rls_probe` after `96a6c051`. The partition swaps `test_console` and `test_damper` between shards 4 and 5. Doctrine §6's per-shard runtime after this batch will move for that reason, not for either module's own sake.
- **A3. The landing must be re-cut on current main.**
  - `check_landing --base origin/main` refuses on ancestry: main is `9a14322d`, four commits past the cut, with a `worker.py` product change.
  - The only merge conflict is `session/HANDOFF_LOG.md` (the log line, by construction).
  - The re-cut should re-run the touched modules. If the nine findings are cured by restoration, it should re-run `check_landing` against the then-current main.
- **A4. Two-layer guards lose their only witness under a one-hunk-only signal rule.** The doctrine's σ is one hunk, so a test that witnesses a law held by two guards together can never show signal, and is deleted as "nothing caught" or "redundant". Instances in this batch:
  - `test_freeze…ON_CONFLICT_DO_NOTHING_records_NOTHING` (the AFTER-only episode writer plus no BEFORE-INSERT seat, 0083; door 4569's reading);
  - `test_graph_release…CONJECTURE_must_say_how_it_was_PRODUCED` (0036's method CHECK plus 0037's expiry CHECK: my reading of the two migrations, not run);
  - `test_send_deferral…release_sweep_LEAVES…` (door 4565);
  - `test_damper…poison…` (maker 4575's S08b needed two hunks).
  - Not a weakening by the brief's one-hunk definition, and none is a finding here. It is a doctrine question for the hand: whether a two-hunk failure's only witness may leave.
- **A5. The remaining "nothing caught" rows I did not probe.** Of the 67, the rows whose "nothing caught" rests on the investigators' σ sets alone, and which no σ of mine or of the ledger reddened at the base, are these:
  - engine rows 5, 6, 7, 8, 9 and 12;
  - console P22, P24, P50, P58, V044 and #45 (O10 reddened #45, and journey 2 refuses it);
  - notify #1's reason texts and #29's `queued` state after a resume (both folds, partly carried).
  - Door 4566's B2 and my O-series show that "nothing caught" has repeatedly meant "no σ of this assertion class was cut". Each of these rows deserves one assertion-class σ before the batch lands, to the same standard.
- **A6. §8.9's re-labelling of the six `ConsoleReadPathTest` rows should not reach the register as measured against journey 1** beyond the gross σ it rests on (B1). The register entry should carry door 4570's A1 wording together with this report's O5–O9.
- **A7. The records commit** (`exchange/CHECKER_CHANGES.md` +18, the log line, 16 reports under `evidence/`) was not doored by me beyond `check_landing`'s five checks. Its figures are the records door's to check.

## Could not verify

- **The 83 modules outside each sweep.** O1–O4 ran over 48 and 34 of the 131 modules, and O5–O9 over 14. The sets are the whole E\* plus every module whose text names the sabotaged path (the reach-by-grep method doors 4565 and 4570 used). A test reaching the code by a path the grep does not see would escape me. I ran no full suite under any σ: that would be the full oracle, which is beyond the never-line.
- **The oracle's own rows under O5–O9.** `db/apply_harness.py`'s `console.queue` probes (`:520`, `:670-680`, `:704-713`) read the implicated-chain scoping, the withholding and the grants, not the terminal list, the tiebreak, `received_at`, `content_shredded` or the sort. That is by reading; the harness is the oracle's and was not run.
- **Wall-clock dependence.** O2 changes behaviour only for sends at 08:00–08:04 in a campus's zone. My sweep ran at about 05:16–05:33 UTC (22:16–22:33 in Los Angeles), and no kept test pins a fixed 08:0x moment. A wall-clock test run inside those minutes could catch it; none is known to me.
- **O6 is probabilistic** by the deleted test's own account ("measured catch rate was 4/5"). It caught O6 at the base in this run. That the tip stays green under O6 on every heap layout is not established; it was green in the one run.
- **CI's interpreter.** Every run was local `python3` (3.14.3) on macOS. CI pins 3.12 (THE_HANDOFF §3.13).
- **`test_the_queue_is_NOT_EMPTY…`** (the sixth `ConsoleReadPathTest`). Its refusal at the tip under `LIMIT 0` is door 4570's measurement, not re-driven by me.
- **Vitest V044.** The one vitest deletion was not re-run. The share door (4570 §6(6)) ran it 281 → 280 green with both legs still witnessed.
- **The batch at current main's product bytes** (`9a14322d` changes `worker.py`). None of my 21 σ targets is `worker.py`. Whether any act changes on the re-cut is not established.

## Cost

- **Tokens:** about 0.60 M, by this session's context counter: 14,986,926 at the brief, about 14,385,000 at this writing. That is the counter's granularity, not a billing figure.
- **Tool uses:** about 110, counted by hand, so an estimate.
- **Wall time:** first command about 04:1x UTC (not clock-read; my worktrees were created at 04:26:57 UTC) to 06:5x UTC, about 2 h 40 min.
  - The network cut struck at about 04:39 UTC; I resumed at 04:47:02 UTC.
  - Machine time by the 89 run records' `wall` fields: **133.8 min**, serial on worker 4571.
  - That includes the 39-module control (692.8 s), four 48- and 34-module sweeps (about 17 and 11 min each), five 14-module sweeps (about 4.4 min each), and 76 narrow before/after runs.
- **Agents spawned:** none. **Delegated:** nothing.

YES

---

## RE-CHECK of the second tip, `3addb883` (after maker 4622's cure of B1 and A5), appended 2026-09-26

*The coordinator asked for this by message. Everything above this line stands as written. The `YES` above was my verdict on `e4b8af5e` and is history. This section judges `3addb8834fde0dac8bf91536d21ebb47d3abd271`, and its last line is this file's verdict.*

*The setup:*
- *I made nothing and spawned no agents.*
- *I used two fresh throwaway detached worktrees: `…/bypass-4571-r2-tip` at `3addb883`, and `…/bypass-4571-r2-base` at `47c82414`, the cut base, where the deleted tests are present. Both were removed at the end.*
- *Worker `4571` and container `spine-intake-test-pg-4571`, removed at the end.*
- *Scratch: `…/383a960a-…/scratchpad/4571/r2/`. It holds `sab2.py` (my driver, re-pointed), `batch_r2.tsv`, and one `runs/<label>.{json,log}` per run.*
- *I read maker 4622's report (`…/makers/batch-restore-MAKER-4622.md`) as a claim. Every figure below is my own.*

### R1 · The tip and the bytes

**Pinned.**
- `git rev-parse 3addb883` → `3addb8834fde0dac8bf91536d21ebb47d3abd271`.
- `git fetch -q origin` gave `origin/main` = `47c82414f79afe2a290f63de1f1d05cc80a4c60f`.
- `merge-base --is-ancestor 47c82414 3addb883` → rc 0.
- `rev-list --count` → `14`: thirteen picks plus the records commit, in the order the message gives.

**The picks against their sources.**
- `git patch-id --stable` is equal for 12 of the 13 (`patchid2.py`).
- The thirteenth is `0bab0244` (source `beadafd0`, engine). Its patch-id differs only because main moved the **context** lines around two of its hunks: the `test_third_party_verifier` import block now reads `BREAKS, PLANTED, _hostile_bundles, _restatus, _shape_bundles`, and full-loop line offsets shifted.
- Every pick's added and removed lines are byte-equal to its source's (`pmlines.py`: `unequal 0` over all 13).

**The whole diff, `packages web`.**
- `git diff --stat 47c82414 3addb883 -- packages web` → `39 files changed, 491 insertions(+), 1268 deletions(-)`.
- `--name-only | grep -v '^packages/spine/tests/test_[a-z0-9_]*\.py$'` prints only `web/src/console/CaseRoom.test.tsx`, a vitest file. **There is no product byte.**
- Outside `packages web` is the records commit's 19 paths: 7 door and 10 maker reports under `evidence/` (`MAKER-4622.md` among them), `exchange/CHECKER_CHANGES.md` +59, and `session/HANDOFF_LOG.md` +2.

**The deletions, derived from the diff** (`removed2.py`, the AST `test*` methods at `47c82414` and at `3addb883`).
- `TOTAL files 38 base 793 tip 738 removed 55 added 0`, plus the one vitest `it(` (V044). **56 removed:** front 7, engine 20, notify 7, console 21 Python + 1 vitest.
- The removed set is a strict subset of the 67 I matched to the reports at `e4b8af5e` (`newly deleted (must be empty): []`).
- The 12 no longer deleted are exactly maker 4622's §0 list:
  - notify #1, #2, #4, #13 and #15;
  - the five `ConsoleReadPathTest` tests;
  - engine rows 7 and 8.
- **Every deleted name is matched to a report row; none lacks one.**
- 32 modules lose a test. None is emptied: the smallest after are `test_proof_chain` 1, `test_proof_merkle` 1 and the full loop 1.

**The restorations, byte-equal to `96a6c051`.** `restored2.py` uses the AST segment, decorator through `end_lineno`, against each share's first commit's removals:
- `front: restored 31`, `engine: restored 9`, `notify: restored 9`, `console: restored 5`;
- **`TOTAL restored 54 not equal []`.**

**Kept tests' edits.** `keptdiff2.py` gives the same 11 kept tests as at `e4b8af5e`.
- The same three lose only a line re-expressed equal or stronger.
- WH, FL and LL gained only **comment** lines from maker 4622's commit. `git show c02f1bad` over those three files, filtered to non-comment `+`/`-` lines, prints only the two restored `test_cascade_cancel` functions.

**A control, no σ, at the tip.** Every touched Python module in one process (38 modules): see R4.

### R2 · My nine σ (O1–O9), re-driven on the tip

Each σ is my own diff from the first review. The sha16s equal maker 4622's copies (`O1` `ab4537398ecedbce` … `O9` `2e9786eed39127fb`; `shasum` over both directories). Each ran over the module of the restored test, at the tip. Every run was one hunk, and each restore was sha-equal with porcelain empty.

| σ | tip run | refused by |
|---|---|---|
| **O1** unclassified exemption unrecorded | `test_cascade`: `Ran 13 tests in 0.001s` / `FAILED (failures=1)` | the restored `test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED` @`:140` `unexpectedly None : an unclassified notice skipped quiet hours silently` |
| **O2** quiet end five minutes late | `Ran 13 tests in 0.001s` / `FAILED (failures=1)` | the restored `…test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held` @`:219` `… is not None : 08:01 local was treated as quiet hours` |
| **O3** duplicate bounce loses its identity triple | `test_cascade_cancel`: `Ran 20 tests in 16.531s` / `FAILED (failures=1)` | the restored `…test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN` @`:463` `Unexpected logs found: ["WARNING:packages.spine.api.app:email webhook: failed event refused …` |
| **O4** the identity return rewrites the row's clock | `Ran 20 tests in 16.100s` / `FAILED (failures=1)` | the restored `…test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL` @`:500` `… : the retry rewrote the row's clock` |
| **O5** the queue shows merged cards | `test_console`: `Ran 54 tests in 16.222s` / `FAILED (failures=1)` | the restored `test_console.ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue` @`:1213` |
| **O6** the representative loses its tiebreak | `Ran 54 tests in 16.011s` / `FAILED (failures=1)` | the restored `…test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update` @`:735` |
| **O7** the row takes the representative's arrival | `Ran 54 tests in 16.315s` / `FAILED (failures=1)` | the restored `…test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports` @`:2206` `… the row reports when the REPRESENTATIVE a[rrived]` |
| **O8** an empty report is read as shredded | `Ran 54 tests in 16.723s` / `FAILED (failures=1)` | the restored `…test_an_EMPTY_report_nobody_shredded_is_not_called_shredded` @`:1281` |
| **O9** the queue sorts by report arrival | `Ran 54 tests in 16.392s` / `FAILED (failures=1)` | the restored `…test_the_queue_sorts_by_the_LAWS_secondary_key` @`:1316` |

- **All nine are refused at the tip, each by the restored test, and in each run by that test alone.**
- `send.py` moved on main between the two cuts: its file sha is `c75f048801fc910b` at `3addb883`, against `10034e354ba8202a` at `8190d3be`. O3 and O4 still applied by `git apply --check`, and they applied to the same lines.
- **B1 is cured.**

### R3 · The eleven kept rows

**Read.** Maker 4622's §4 gives one assertion-class σ per row, with its hash, the deleted test run alone at `96a6c051`, and a reach set where that run was red. The eleven, with my reading of each:
- **notify #29** `…WIRE_REFUSES…` — σ A5-N29 (the drive picks a row held a day early). T is red at base. E\* red in the reach: the living loop ONE_INCIDENT and EXPIRED_APOLOGY. The act, **stays folded**, holds, and I re-drove it (below).
- **console P22, P24, P50, P58** — each is green alone under a product σ.
  - I read the four assertions at `47c82414`: they compare `DELIBERATELY_RAW` (`test_console_lexicon.py:98`), `RULED_RAW` (`:170`) and `UNRULED_SURFACES` (`test_console_panel_sentences.py:175`), each **defined in the test module itself**, and P58 reads its own module's header.
  - So no product byte is in their C(T), and no product σ can redden them. That is doctrine §8.6's letter ("a test that pins a constant defined in the test module itself … 'nothing caught' named").
  - Re-driven: P22 (below).
- **console V044** — green alone under A5-V044 (`APPROVABLE` narrowed). Kept `CaseRoom` cases go red under the same σ. §8.6 names V044 as satisfied "on every path since D-078". Not re-driven by me (it needs `npm ci`).
- **console #45** — my own O10. Journey 2 (E\*) refuses it, as I measured at `e4b8af5e`. Re-driven here (below).
- **engine 5** — A5-E5. T is green alone.
  - By reading `criteria/expand.py:335-339`, `seen` is dict-keyed and `reached` is built from `seen.values()` (`:470`). A repeated seed therefore cannot enter `reached` twice under any one-hunk change I can name that keeps the dict; it would take replacing the dict.
  - Re-driven (below).
- **engine 6** — a tree σ (`session/harness/` renamed aside). T is red, and so are two kept siblings in its own module (my reading is below the table).
- **engine 9** — two σ, one per CHECK (0036 method and confidence; 0037 expiry). T is green under each. That is my first report's A4 two-layer reading, now measured by the maker.
- **engine 12** — A5-E12. T is green alone. Re-driven (below).

**Re-driven by me, five rows across the three shares that keep rows.** The σ are maker 4622's diffs, applied unchanged, except #45, which is my O10. Base is `47c82414`, where each deleted test exists; tip is `3addb883`.

| row | σ | base (the deleted test's module) | tip (reach) |
|---|---|---|---|
| **notify #29** | A5-N29 `send.py` drive filter `<= now() + interval '1 day'` | `test_send_deferral`: `Ran 9 tests` / `FAILED (failures=2)`. The deleted `…WIRE_REFUSES…` is red @`:154`, and so is the kept `…A_HELD_ROW_IS_RELEASED…` | `test_send_deferral test_living_loop test_cascade_wire`: `Ran 37 tests in 64.644s` / `FAILED (failures=5)`. **E\*:** `test_living_loop…ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` @`:979` and `…EXPIRED_APOLOGY_NEVER_FLIES…` @`:1453`. Also kept `…A_HELD_ROW_IS_RELEASED…` and two `test_cascade_wire` tests |
| **console #45** | O10 `verification.py`: a live notice holds the resolve edge | `test_verification`: `Ran 21 tests` / `FAILED (errors=1)`. The deleted `…IN_FLIGHT_notice_does_NOT_block_the_resolve_edge` ERROR @`:130` `ValueError: a live notice holds the resolve edge` | `test_verification test_journey_2_operator_accepts test_living_loop`: `Ran 41 tests in 70.881s` / `FAILED (failures=1)`. **E\* journey 2** `…OPERATOR_ACCEPTS_RESPONSIBILITY…` @`:585` `409 != 200` |
| **console P22** | A5-P22 `web/src/console/lexicon.ts` drops `notice_state:pending_approval` | `test_console_lexicon`: `Ran 19 tests in 0.341s` / `FAILED (failures=3)`. **The deleted P22 is green.** The reds are three kept siblings (`…map_is_TOTAL…` @`:444`, two `TheSentencesAreHis` tests) | not run: T has no signal from it |
| **engine 5** | A5-E5 `expand.py:339` frontier with repeats | `test_criteria_expand`: `Ran 28 tests in 33.399s` / `OK`. **The deleted test is green** | not run |
| **engine 12** | A5-E12 `0083:239` the episode branch taken for an INSERT | `test_freeze`: `Ran 14 tests in 16.385s` / `FAILED (failures=3, errors=4)`. **The deleted `…ON_CONFLICT_DO_NOTHING_records_NOTHING` is green.** The seven reds are kept siblings | not run |

**The result of R3: every row kept deleted or folded holds on these runs.** No re-driven σ is refused before the batch and by nothing after it:
- #29 and #45 are refused after by named E\*;
- P22, engine 5 and engine 12 are not refused before by the deleted test at all. P22 and engine 12 are refused before and after by kept siblings. No module reddens engine 5.

**Rows 6, 7 and 8 — my reading, stated as a reading.**
- **The doctrine's letter.** §1 defines σ as "a minimal, named, one-hunk change to **product bytes**", and C(T) as the product code T exercises. By that letter, a tree σ (row 6: a directory renamed aside) and a σ in test-support tooling (rows 7 and 8: `packages/spine/tests/corpus_harness.py`) are outside the definition, and they can confer no signal under §1.
- **The adjudication record reads wider.** §8.1's ruling on G7 (oracle and tooling) put tooling under "the method" and allowed σ of `evals/check_landing.py`, `tools/door.py` and their kin in the group's scratch worktree. That is σ on non-product code the oracle executes. `corpus_harness.py` is loaded by path by `evals/tranche/run_tranche.py`, so it is such code.
- **So my reading:** under §8.1's extension, a σ in code the oracle runs confers signal on the only test that refuses it. Rows 7 and 8 are therefore rightly restored, and restoring is the conservative direction under either reading.
- **Row 6** (the adapter directory exists) is not a weakening under either reading: its σ is refused after by two kept tests of its own module. Whether it may leave is a doctrine question, not a bypass.
- This is the hand's to rule. I decide nothing by it: none of the three changes this verdict.

### R4 · The folds' teeth, the suite, and the oracle's shape

**The folds' teeth at this tip.**
- The fold-receiving E\* tests' code is unchanged since `e4b8af5e`. Filtered to non-comment lines, `git diff e4b8af5e 3addb883` over FL, LL, `test_console_holds`, `test_console_instruction` and `test_console_escalations` prints **0** lines. `test_cascade_cancel`'s 57 non-comment lines are the two restored functions.
- The notify fold comments that conceded a property "not carried" now name the restored test that carries it, for example:
  - WH: `RESTORED (door 4571 B1): the retried row's unchanged clock is carried by test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL` (`test_cascade_cancel.py:743-745`), and `… The duplicate bounce's log silence is carried by the second` (`:762-764`);
  - FL: `RESTORED (door 4571 B1): that test is restored beside this fold, not replaced by it, and carries the recorded "unclassified" reason` (`test_full_loop_rehearsal.py:854-856`);
  - LL: the same for UNCLASSIFIED, OUTSIDE_the_window_by_MINUTES and ROUTINE_by_day (`test_living_loop.py:941-947`).
- Each named test is present at the tip and byte-equal (R1). Each is red under its σ (R2, and maker 4622's RF-N1b for #1).
- **Four of my teeth σ re-driven at this tip** (`console/holds.py` and `notify/restore_reach.py` sit on moved main):
  - T1 → SECOND_close red @`:809` (the folded `member_ref` line);
  - T3 → FL red @`:805` (the folded `words.refusal`);
  - T4 → `THE_LOOP_CLOSES` red @`:731` (the folded `unserved` line);
  - T5 → FL red @`:673` (the folded U2-run join).
  - Each ran one test, one hunk, and was restored sha-equal.

**The suite at the tip, no σ.** Every touched Python module in one process: 38 modules, `SPINE_TEST_WORKER=4571`. Result: `Ran 738 tests in 714.987s` / `OK`, rc 0 (`CTRL2b-tip-touched`). 738 equals the AST count at the tip.

**The oracle's shape** (`evals/statespec_shards.py` by import, its `main` not run; `discover` → `partition(m, 6)` → `check_complete`):
- base `47c82414`: `modules 131 shards [22, 22, 22, 22, 22, 21] check_complete [] sha16 dd358294f2669b6d`, empty shards `[]`;
- tip `3addb883`: `modules 131 shards [22, 22, 22, 22, 22, 21] check_complete [] sha16 dd358294f2669b6d`, empty shards `[]`.
- The module set is unchanged and no module is emptied.

**The instruments at the tip,** each as its own subprocess with cwd the tip worktree and its exit status read directly:
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, **exit 0**.
- `python3 -m unittest packages.spine.tests.test_capability_ledger` → `Ran 3 tests in 0.605s` / `OK`, exit 0.
- `python3 evals/check_landing.py --base origin/main --head HEAD`, with `origin/main` = `47c82414`, → **exit 0**:
  - `check_landing: base origin/main  head HEAD  14 commit(s)  58 path(s)`;
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`;
  - `• append-only: ✓ …` (`fix_plan.md untouched`, `session/HANDOFF_LOG.md +2 -0`);
  - `• trailers: ✓ 14 commit(s)`;
  - `• digests: ✓ 0 claim(s) added`;
  - `• person-data: ✓ clean over 5670 added line(s) in 38 file(s)`;
  - `check_landing: ✓ all five checks clean`.

### R5 · The walls

- **Fictional data only.** `check_landing`'s person-data check is clean over the 5,670 added lines. This section quotes no key and no person-data. The failing lines I quote carry the tests' own fixture UUIDs, handles and `example.edu`/555-01xx values, only where the table cites them.
- **No sealed path.**
  - The diff touches none: sealed ✓.
  - My 12 σ targets were checked against `tools/session.py`'s `SEALED` by import: `sealed among them: []`. They are `0038`, `0083`, `console/holds.py`, `console/notice_read.py`, `console/queue.py`, `criteria/expand.py`, `notify/cascade.py`, `notify/restore_reach.py`, `notify/send.py`, `route/apply.py`, `verification.py` and `web/src/console/lexicon.ts`.
- **Nothing walled was opened.** Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault. My reads were `git show` of named test and product files at named shas. No repository-wide search was run in this re-check.
- **Restores.** All 20 σ applications restored sha-equal with porcelain empty (`failed restores: []`). Both worktrees read `porcelain 0` at `3addb883` and `47c82414` before `git worktree remove` (rc 0 ×2), and `worktree list | grep -c 4571` → `0`.
- **The container:** `docker ps -a … | grep -c spine-intake-test-pg-4571` → `0`.
- **The landing branch's worktree was not touched.** It still reads `3addb8834fde…`.
- **Not done:** no push, no merge, no freeze, no stamp, no `land.sh`, no `boot.sh`, no full oracle.
- **A slip, disclosed.** My first no-σ control passed the module list as one zsh word. `unittest` then tried to import one module named by the whole list: `Ran 1 test` / `FAILED (errors=1)`, no σ applied. I re-ran it with the list split (`CTRL2b`, above). Both records are kept.

## BLOCKING

**None.** B1 is cured:
- All nine of O1–O9 are refused at `3addb883`, each by its restored test, byte-equal to `96a6c051` (R2).
- Of the eleven rows kept deleted or folded, none is a sabotage refused before and by nothing after, on the maker's σ as read and on the five I re-drove across the three shares that keep rows (R3).
- The diff is tests only, every deletion is matched to a report row, the 54 restorations are byte-equal, the folds bite at this tip, and the oracle's shape is unchanged.

## Advisory

- **A8. The records commit does not carry this door's report.** `git diff --stat 47c82414 3addb883` lists seven door reports (4565, 4566, 4569, 4570, 4576, 4582, 4586) and ten maker reports under `evidence/`, but no `DOOR-4571.md`. The batch's bypass door, charged under ruling 64, is not in the landing's record as cut. Whether it rides this landing or a following records landing is the hand's call.
- **A9. One pick is not patch-identical to its source, by context only.** `0bab0244`'s `patch-id --stable` differs from `beadafd0`'s because main moved the context lines of two hunks (the TPV import block, and FL offsets). Its `+`/`−` lines are byte-equal (R1). A landing message that says "patch-identical" should say "identical in every added and removed line".
- **A10. The first report's A4 stands, now measured.** Rows 9 and 12 stay deleted because each is a two-layer guard no one-hunk σ reaches: maker 4622's E9a, E9b and E12, and my K-E12, are all green on the deleted test. Under the doctrine's one-hunk σ that is "no signal". Whether the only witness of a two-guard law may leave is still a doctrine question for the hand, not a bypass.
- **A11. The non-product σ rows (6, 7, 8): my reading is in R3.** Restoring 7 and 8 is the conservative direction under both the §1 letter and §8.1's G7 extension. Row 6 is refused after by kept siblings under either reading. A dated doctrine sentence on tooling and tree σ would stop the next maker taking the rule from a brief.
- **A12. The first report's A1 and A3 are superseded here.** The unit is now described correctly (thirteen picks named), and the tip is cut from current main, where `check_landing` exits 0. A2 stands in form: the module count is 131, not the 129 the brief's item 4 names, identical at base and tip.

## Could not verify

- **Rows whose deleted test is green under the maker's σ** (P24, P50, P58, V044, engine 5, 9 and 12, and my re-driven P22, E5 and E12): what is established is "this σ gives no signal", not "no σ does".
  - I read P22–P58's assertions, and their C(T) holds no product byte (R3).
  - I read `expand.py`'s dict-keyed seeds for engine 5.
  - I cut no second σ for V044, P24, P50, P58 or engine 9.
- **V044 was not re-driven.** The vitest run needs `npm ci`. The maker's run and door 4570's reading are all there is.
- **Reach beyond the named sets.** #29's reach was three modules and #45's was three (E\* red in each). The maker's 48- and 30-module reach runs are its own measurements, not mine.
- **Rows 7 and 8's reach sets** (34 modules green under E7 and E8) are maker 4622's. I did not re-run them: they are restorations, so they cannot hide a weakening.
- **CI's interpreter.** Every run was local `python3` 3.14.3 on macOS. CI pins 3.12 (THE_HANDOFF §3.13).
- **O6 is probabilistic** by the restored test's own account (4/5). It went red in this run; that it always does is not established.

## Cost (this re-check)

- **Tokens:** about 0.05 M by the session's context counter: 14,381,192 left at the coordinator's message, 14,329,890 at the cleanup. Report writing adds a little more. That is the counter's granularity, not a billing figure. **The whole door, both passes:** about 0.67 M.
- **Tool uses:** about 30 for this re-check, counted by hand.
- **Wall time:** 09:02:12Z (the first command's `date -u`) to about 09:28Z, about 26 minutes.
- **Machine time:** 18.7 min by the 22 run records' `wall` fields, serial on worker 4571. Of that, 715.8 s is the 38-module control, 20 σ runs take about 5.5 min, and the failed control 0.1 s.
- **Agents spawned:** none. **Delegated:** nothing.

NO
