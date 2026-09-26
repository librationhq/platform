*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER REPORT — the deletion batch, batch-engine share (G2a · G2b · G7 · G6a · G5 · G3a) — worker 4557

*Maker 4557 (Claude Opus 5.5). Brief: `scratchpad/briefs/batch-engine-MAKER-4557.md`. I spawned no agents. I did not land, merge, open a pull request or touch `main`. Written 2026-09-25 23:26 IST (17:56:49Z by `date -u`).*

## 0. The tip, the branch, the revert

- **Tip built on:** `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305`. Command: `git -C "…/Libration AI Platform" fetch origin` and then `git rev-parse origin/main` at 17:02:58Z. Re-read after the push, it was unchanged.
- **Worktree:** `~/Work/.libration-platform-worktrees/batch-engine-4557`, branch `claude/batch-engine-4557`. I left it in place for the doors.
- **Container:** `spine-intake-test-pg-4557` (`SPINE_TEST_WORKER=4557`). Every runner removes it with `docker rm -f -v` after its last module. At the end `docker ps -a --format '{{.Names}}' | grep -c 4557` printed `0`.
- **One commit, pushed:** `beadafd0ee54921c0a309986961cc6921e510624`. I checked `git rev-parse HEAD origin/claude/batch-engine-4557` after `git fetch`, and both lines printed that sha.
- `git log --oneline origin/main..HEAD`:
  `beadafd0 test: the deletion batch, engine share (G2a G2b G7 G6a G5 G3a) — 17 deleted, 12 folded into their end-to-end tests, 1 strengthened (maker 4557)`
- `git -C <worktree> status --porcelain | wc -l` after the commit printed `0`.
- **Revert:** `git revert beadafd0ee54921c0a309986961cc6921e510624`. It restores all 29 tests, the strengthened assertion's old word, and the E\* tests' pre-fold bytes.
- **Trailer block** (contiguous):
  - `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051`
  - `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`
  - `Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N`

  I used the brief's `Co-Authored-By` form. The harness reminder asked for `Claude Opus 5.5 (1M context)`. `check_trailers` keys on the trailer name only, so both forms pass.
- **Landing checker:** `python3 evals/check_landing.py --base origin/main --head HEAD`, run in the worktree. It printed `check_landing exit 0` and `check_landing: ✓ all five checks clean`. The five lines were: sealed ✓ (none of the 12 sealed paths touched); append-only ✓ (`fix_plan.md` and `session/HANDOFF_LOG.md` untouched); trailers ✓; digests ✓ (0 claims); person-data ✓ (`clean over 118 added line(s) in 10 file(s)`).
- **The push was gated on the checker's own exit status**, never through a pipe. The Python wrapper `sys.exit(p.returncode)` was followed by `&& git push -u origin claude/batch-engine-4557`, and the chain printed `push-chain rc=0`.

## 1. Totals (definitions, then numbers)

*"Row" means one test disposed in my share's report lines. G2b's two DELETE-E seal tests are also two of G2a's 36 "nothing caught" rows; they are counted once. The share has 90 row mentions and 88 distinct tests.*

| outcome | tests | how counted |
|---|---:|---|
| **deleted** (DELETE with E named, or "nothing caught") | **17** | the table in §2, rows marked DELETE |
| **folded** (the assertion moved into the named E\* first, then T deleted) | **12** | rows marked FOLD |
| **strengthened** | **1** | `test_campus_window::CampusWindow.test_NO_TIMEZONE_is_unconfigured_NOT_a_guessed_clock` |
| **left, re-derivation says KEEP** (a σ in the named ledger reddened T with every named E\* green) | **49** | G2a 38 (5 named + 31 criteria rows via G2b + 2 via G6a) · G3a 11 |
| **left, PR-17 control** (the brief names it KEEP) | 1 | `test_notify_dispatch…test_AN_UNCHANGED_EPOCH_PROCEEDS` |
| **left for another reason, stated in §4** | 6 | 3 FOLDs E cannot carry · 1 act the report does not determine · 1 condition not established · 1 whose deletion would make a product docstring false |
| **held out, untouched** (founder's ruling pending) | 2 | G2b's two two-layer refusals |
| **total** | **88** | 17 + 12 + 1 + 49 + 1 + 6 + 2 |

**Tests removed from the suite: 29** (17 + 12). By module, from the `Ran N` lines of §5:

| module | before | after | Δ |
|---|---:|---:|---:|
| `test_criteria_declared` | 26 | 24 | −2 |
| `test_criteria_dedupe` | 16 | 9 | −7 |
| `test_criteria_expand` | 28 | 27 | −1 |
| `test_criteria_people` | 25 | 23 | −2 |
| `test_criteria_seal` | 36 | 34 | −2 |
| `test_adapter_sources` | 17 | 16 | −1 |
| `test_tranche_stop_law` | 42 | 40 | −2 |
| `test_graph_release` | 24 | 22 | −2 |
| `test_proof_chain` | 2 | 1 | −1 |
| `test_proof_merkle` | 2 | 1 | −1 |
| `test_console_posture` | 11 | 10 | −1 |
| `test_freeze` | 14 | 13 | −1 |
| `test_notify_compose` | 24 | 20 | −4 |
| `test_q34_q35` | 3 | 2 | −1 |
| `test_route` | 30 | 29 | −1 |

The sum is −29. No module is emptied: the smallest remaining are `test_proof_chain` 1 and `test_proof_merkle` 1.

## 2. The table — every test touched

*Report paths are under `…/scratchpad/investigations/`. "G2a:273" means line 273 of `dispositions-G2a-INV-4541.md`, and the other groups follow the same pattern (G2b = 4542, G7 = 4524, G6a = 4538, G5 = 4520, G3a = 4517). E\* is written with its module; `FL` = `test_full_loop_rehearsal::FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`.*

| # | test (full name) | act | E (or "nothing caught") | source line | re-derivation (conditional rows) |
|---|---|---|---|---|---|
| 1 | `test_criteria_declared::DeclaredDependencies.test_HIGH_NEED_COMES_FROM_THE_ONTOLOGY_NOT_FROM_THIS_CODE` | DELETE | FL (σ 188, 266) | G2b:177, G2b:343 | G3a, G5, G2a reports: no hit on the name; G6a/G6b/G3b/G4a/G2a σ records: reddened only on G2b 188/266, E\* red on both → condition met |
| 2 | `test_criteria_dedupe::Dedupe.test_A_LATER_REASON_INVALIDATES_THE_DEDUPED_SET` | DELETE | FL (σ 279; 207 crashes both) | G2b:196, G2b:343 | not conditional; the σ records show only G2b 207/279, E\* red |
| 3 | `test_criteria_seal::SealAssessment.test_THE_ENGINES_OWN_VALUES_PASS_THE_LAW_IT_IMPOSES` | DELETE | FL (σ 207, 210, 278) | G2b:234, G2b:343 (also G2a:843, "nothing caught by G2a's σ") | G3a/G5 silent; G2a (4541): nothing caught → met |
| 4 | `test_criteria_seal::SealAssessment.test_THE_SEAL_CARRIES_EVERY_THRESHOLD_SECTION_5_6_NAMES` | DELETE | FL (σ 207, 210, 278) | G2b:243, G2b:343 (also G2a:851) | as row 3 |
| 5 | `test_criteria_expand::Expansion.test_A_REPEATED_SEED_IS_ONE_SEED` | DELETE | "nothing caught" | G2b:118, G2b:345 | G5 silent (no hit); σ records: only G2b-140, which is **void** by G2b §1 → met |
| 6 | `test_adapter_sources::AdapterClaimsAreSourced.test_the_adapter_directory_is_there` | DELETE | "nothing caught" | G7:3907, G7:4519 | firm |
| 7 | `test_tranche_stop_law::TrancheStopLaw.test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE` | DELETE | "nothing caught" | G7:4075, G7:4533 | firm |
| 8 | `test_tranche_stop_law::TestTheScopeDisclosureAgainstTheReference.test_the_REFERENCES_class_set_has_not_drifted_under_the_pin` (+ its only helper `_reference_sites`) | DELETE | "nothing caught" | G7:4163, G7:4534 | firm |
| 9 | `test_graph_release::GraphReleaseTest.test_a_CONJECTURE_must_say_how_it_was_PRODUCED` | DELETE | "nothing caught" | G6a:199, G6a:379 | firm; σ records: 0 σ reddened it |
| 10 | `test_proof_chain::ProofChain.test_THE_WALK_FOLDS_INTO_A_CHAIN_THAT_RECOMPUTES` | DELETE | the E\* of `test_third_party_verifier` red on σ 034/036 | G5:64-70, G5:756 | G3a's report does not name it; G6/G3b/G4a/G2 σ records: 0 σ → met (see §4.8 on G3a's reduced run set) |
| 11 | `test_console_posture::SendPostureTest.test_a_campus_that_never_threw_its_switch_is_OPEN` | DELETE | "nothing caught" | G3a:282, G3a:379 | G4a/G3b/G6a/G6b/G2 σ records: 0 σ → met |
| 12 | `test_freeze::FreezeEpisodes.test_an_ON_CONFLICT_DO_NOTHING_records_NOTHING` | DELETE | "nothing caught" | G3a:271, G3a:374 | G6b ledger (`4539/ledger/*.json`) and G6a runs: 0 σ → met |
| 13 | `test_notify_compose::TheSignedContent.test_the_trigger_says_WHY_in_the_catalog` | DELETE | "nothing caught" | G3a:161, G3a:365 | G6a/G6b: 0 σ → met |
| 14 | `test_q34_q35::Q34Q35.test_the_sweeper_LEAVES_a_notice_whose_clock_has_NOT_passed` | DELETE | `test_living_loop::LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` and `…test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (both red on G3b σ 115) | G3a:233, G3a:368 | G3b σ 115 reddens it, with those two E\* red (`4518/results/G3b-115-expire_due_notices-a/p3_*.json`) → not KEEP. "Nothing caught" is replaced by the E\* that σ 115 reddens |
| 15 | `test_notify_compose::Composition.test_AN_APPROVAL_BINDS_THE_CURRENT_ASSESSMENT_NOT_A_STALE_ONE` | DELETE | FL (C26, C27) | G3a:147, G3a:361 | G2/G3b/G6 σ records: 0 σ → met; G3a's open item 3 (re-run the deciding σ first) done: §6.3 |
| 16 | `test_notify_compose::Composition.test_AN_APPROVAL_NEEDS_AN_ASSESSMENT_TO_BIND` | DELETE | `test_console_reject::RejectRoute.test_a_notice_the_seat_CANNOT_COUNT_can_still_be_REFUSED` (C16) | G3a:148, G3a:362 | as row 15; §6.3 |
| 17 | `test_notify_compose::Composition.test_COMPOSITION_BINDS_THE_SEALED_SNAPSHOT` | DELETE | FL (C27) | G3a:154, G3a:363 | as row 15; §6.3 |
| 18 | `test_route::RouteSealAndStateTest.test_the_card_MOVE_and_its_EVENT_are_atomic` | FOLD | `test_console_holds::Holds.test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED` (one of G2a's four named E\* on σ 042) | G2a:288, G2a:987 | G2b §2b (G2b:271): "C(T) runs no G2b function"; G5/G4b silent → met |
| 19 | `test_criteria_declared::DeclaredDependencies.test_THE_UNION_ADDS_TO_WHAT_STEP_3_FOUND` | FOLD | FL | G2b:189, G2b:344 | G3a/G5 silent; σ records: G2b 198/266 only, E\* red → met |
| 20 | `test_criteria_dedupe::Dedupe.test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY` | FOLD | FL | G2b:198, G2b:344 | not conditional |
| 21 | `test_criteria_dedupe::Dedupe.test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN` | FOLD | FL | G2b:200, G2b:344 | not conditional |
| 22 | `test_criteria_dedupe::Dedupe.test_DEDUPE_PUTS_THE_PEOPLE_ON_THE_AUDIENCE_AND_KEEPS_THE_REASONS` | FOLD | FL | G2b:201, G2b:344 | not conditional |
| 23 | `test_criteria_dedupe::Dedupe.test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND` | FOLD | FL | G2b:202, G2b:344 | not conditional |
| 24 | `test_criteria_dedupe::Dedupe.test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP` | FOLD | FL | G2b:203, G2b:344 | not conditional |
| 25 | `test_criteria_dedupe::Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT` | FOLD | FL | G2b:206, G2b:344 | not conditional |
| 26 | `test_criteria_people::ResolvePeople.test_A_TIED_SORT_KEY_RESOLVES_TO_THE_SAME_ROWS_EVERY_REPLAY` | FOLD | FL | G2b:154, G2b:344 | G3a/G5 silent; σ records: G2b 146/166 (and the void 161), E\* red → met |
| 27 | `test_criteria_people::ResolvePeople.test_THE_CARD_BINDING_SURVIVES_INTO_THE_AUDIENCE` | FOLD | FL | G2b:159, G2b:344 | G3a/G5 silent; σ records: G2b 146/177/207 (and the void 161), E\* red → met |
| 28 | `test_graph_release::GraphReleaseTest.test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology` | FOLD | FL (the first E\* G6a names among the 44 red on S51) | G6a:198, G6a:381 | firm; σ records: only S51, E\* red |
| 29 | `test_proof_merkle::ProofMerkle.test_merkle_root_matches_RFC6962_known_answers` | FOLD | `test_third_party_verifier::TheStandaloneVerifier.test_z_the_UNTAMPERED_bundle_is_GREEN` (one of the four E\* G5 names on σ 007/008) | G5:97-103, G5:757 | firm; σ records: 0 σ outside G5 |
| 30 | `test_campus_window::CampusWindow.test_NO_TIMEZONE_is_unconfigured_NOT_a_guessed_clock` | STRENGTHEN (`"timezone"` → `"no timezone"`) | witness of σ 083 | G2a:136-139, G2a:974 | — |

## 3. The re-derivations, one line per conditional row

*Method. First I searched the named group's report for the test's name (`scratchpad/4557/find.py`, a substring search over each report). Then I searched the σ ledgers that survive in the scratchpad (`scratchpad/4557/sole.py`). Those are G6b `4539/ledger/*.json`, G6a `4538/runs/*/*.json`, G3b `4518/results/G3b-*/*.json`, G2a `4541/runs/G2a-*/*.json`, G2b `4542/sigma/G2b-*/*.json` and G4a `g4a/ledger*.jsonl`. For each σ, the script lists every σ that reddened the test and whether any E\* test was red among the modules that σ ran. The E\* list is `4518/estar.json`, read by short name; 171 distinct short names parse from it. A row is **KEEP** when some σ reddened it with no E\* red. G3a's and G5's own σ records were lost in the 07:30 IST reboot, and their reports say so; for those groups only the report text can be searched.*

**G2a (INV-4541) — the 6 FOLDs**
- `test_route::…test_an_unresolvable_route_seals_route_exception_with_its_path` → **KEEP.** G2b:267 reads "KEEP · red on σ: 8†, 19°", and σ 19 is ° (no E\* test executes the code).
- `test_route::…test_the_statespec_REFUSES_routing_from_a_state_it_does_not_rule` → **KEEP.** G2b:268 reads "KEEP · red on σ: 269*" (its covering E\* ran green).
- `test_workorder::…test_a_FOREIGN_closed_at_acknowledged_WALKS_THROUGH_in_progress` → **KEEP.** G2b:289 reads "KEEP · red on σ: 8†, 18*, 43*, 44".
- `test_route::…test_the_card_MOVE_and_its_EVENT_are_atomic` → condition met; FOLDED (row 18).
- `test_route::…test_the_target_state_comes_FROM_the_statespec_not_from_this_code` → condition met (G2b §2b: "no G2b σ reddens it"; G5 silent). **Not folded: E cannot carry it** (§4.1).
- `test_workorder::…test_the_TIMESTAMP_survives_any_DateStyle` → condition met (G2b §2b "no G2b σ reddens it"; G5 silent). **Not folded: E cannot carry it** (§4.2).

**G2a — the 36 "nothing caught" (its §4.8)**
- 31 tests of `test_criteria_seal` → 29 are **KEEP** by G2b's own dispositions (G2b:212-247: KEEP or KEEP (§5), each with a `*` or `°` σ). The other 2 (`…ENGINES_OWN_VALUES…` and `…SEAL_CARRIES_EVERY_THRESHOLD…`) are G2b's DELETE-E rows and were deleted as rows 3–4, with E = FL, not "nothing caught".
- 2 tests of `test_criteria_expand` → **KEEP** by G2b: `…AN_UNNAMED_ADJACENCY_AT_THE_MARGIN_IS_FOLLOWED_AND_SAYS_SO` (G2b:110, σ 124\*) and `…THE_BOUND_THE_TRAVERSAL_RAN_WITH_IS_THE_BOUND_SEALED` (G2b:127, σ 135\*).
- `test_workorder::…test_a_CONTROL_CHARACTER_cannot_enter_the_REGISTRY_or_the_GRAPH` → **KEEP.** G6a σ 211 (a 0045 law) reddens it: `4538/runs/G6a-211/test_workorder.json` → FAIL. G6a §3c reads "work_orders … 0045:67/83/91/98/123 … → test_workorder (10 laws)", "on these σ those tests are the only red among the modules run", and E\*-core stayed green on every σ except 244 and S51 (G6a §2.1).
- `test_workorder::…test_a_RELEASE_NAMED_WITH_SPACES_cannot_be_RATIFIED` → **KEEP.** Same σ 211 and the same record.
- `test_route::…test_the_literal_is_READ_from_the_statespec_not_chosen_here` → **not established; left** (§4.4).

**G2a — the 3 FOLD/DELETE conditional (its §4.8)**
- `test_workorder::…test_OUR_OWN_close_BEFORE_the_ack_walks_NOTHING_the_F008_guard` → **KEEP.** G2b:286 reads "KEEP · red on σ: 8†, 18*, 43*".
- `test_assignment::AssignmentSchema.test_the_ACK_ADVANCES_THE_CARDS_RESOLVE_AXIS_clocked_and_sealed` → **KEEP.** G2b:280 reads "KEEP · red on σ: 8†, 43*".
- `test_workorder::…test_a_STRANDED_pre_crossing_row_is_COUNTED_and_never_REDRAFTED` → G5's report is silent on the name. G5 σ 137 on `_draft_work_orders` is "uncaught — every covering module run, all green" (G5 appendix row 137), so the condition is met. **The act is still undetermined**, and the test is left (§4.3).

**G2b (INV-4542)** — conditions on G3a, G5 and 4541, "taken as met where silent" (the brief):
- G3a's and G5's reports carry none of the 15 names.
- G2a's report names only rows 3–4, as "nothing caught by G2a's σ".
- The surviving σ records show no σ outside G2b reddening any of the 15, except the two **void** G2b σ 140 and 161 (G2b §1).
- All 15 conditions are met. `…THE_RULES_COME_FROM_THE_ONTOLOGY_NOT_FROM_THIS_MODULE` is not folded (§4.1).
- **Held out, untouched:** `test_criteria_declared::…test_AN_UNRATIFIED_ONTOLOGY_REFUSES_RATHER_THAN_FLAGGING_NOBODY` and `test_criteria_expand::…test_AN_EMPTY_RULE_SET_REFUSES_INSTEAD_OF_RETURNING_THE_SEEDS`.

**G5 (INV-4520)**
- `test_proof_chain::…THE_WALK_FOLDS…` is conditional on G3a. G3a's report does not carry the name. G3a's σ of `notify/draft.py::assess_and_draft` and `compose.py::record_approval` that could reach T's literals (C12 and C25) were run on the **reduced** set (G3a §1: G3a's 13 modules ∪ the 25 E\* modules), which does not include `test_proof_chain`. Both reddened E\* (`FL`) (G3a §2a), so neither could make T a sole witness. Condition met under the brief's "silent" rule; the reduced set is disclosed in §4.8.

**G3a (INV-4517)** — provisional on G6, G4a and G3b. Its open item 2 table is at G3a:361-380.
- `test_epoch_hold::NullClockRows.test_a_NULL_clock_row_on_an_ACTIVE_notice_is_swept` → **KEEP.** G6b σ 003 (`send_policy_global_send_freeze_seeded_unfrozen-SEED`) reddens it with no E\* red (`4539/ledger/G6b-003-…json`).
- `test_q34_q35::…test_the_SWEEPER_expires_a_notice_on_the_human_set_clock` → **KEEP.** G3b σ 116 reddens it alone. The G3b appendix reads "p3 re-run: 1 red", and `results/G3b-116…/p3_test_living_loop.json` shows every living-loop test ok.
- `test_q34_q35::…test_the_sweeper_LEAVES_a_notice_whose_clock_has_NOT_passed` → not KEEP. G3b σ 115 reddens it with 2 E\* red. **DELETED** (row 14), with E named.
- `test_freeze::…test_a_named_bare_sql_flip_WRITES_THE_EPISODE_ITSELF` → **KEEP.** G6b σ 137 (`send_policy_freeze_is_an_episode-TRIGGER`), no E\* red.
- `test_freeze::…test_one_GLOBAL_upsert_is_EXACTLY_one_episode` → **KEEP.** G6b σ 135 and 137, no E\* red (σ 134 also reddens it, with E\* red).
- `test_freeze::…test_an_ON_CONFLICT_DO_NOTHING_records_NOTHING` → 0 σ in any surviving ledger. **DELETED** (row 12).
- `test_send_policy::…test_BOTH_SWITCHES_BUMP_THEIR_OWN_VERSION_ON_A_REAL_FLIP` → **KEEP.** G6b σ 009 and 011 (the version-bump triggers), no E\* red. G3a itself wrote "expect KEEP".
- `test_send_policy::…test_under_cap_unfrozen_PROCEEDS_and_the_cap_is_the_RATIFIED_150` → **KEEP.** G6b σ 002 (the 150 seed) and 301, no E\* red. G3a itself wrote "expect KEEP".
- `test_notify_compose::…test_the_trigger_says_WHY_in_the_catalog` → 0 σ. **DELETED** (row 13).
- `test_notify_compose::…AN_APPROVAL_BINDS_THE_CURRENT…`, `…AN_APPROVAL_NEEDS_AN_ASSESSMENT…` and `…COMPOSITION_BINDS…` → 0 σ outside G3a in any surviving ledger. **DELETED** (rows 15–17). I first re-made G3a's deciding σ (C16, C26, C27), as its open item 3 asks: §6.3.
- `test_notify_dispatch::…test_AN_UNCHANGED_EPOCH_PROCEEDS` → **KEEP (PR-17)** as the brief rules. It is the fence's can-it-fail control (G3a:169).
- `test_freeze::…test_three_tenant_acts_are_EXACTLY_three_episodes` (FOLD) → **KEEP.** G6b σ 141 (`tenant_send_freeze_is_an_episode-TRIGGER`), no E\* red.
- `test_console_posture::…test_a_campus_freeze_carries_its_NAMED_HUMAN_and_REASON` (FOLD) → **KEEP.** G6b σ 141, no E\* red.
- `test_console_posture::…test_the_ATTRIBUTION_holds_when_episodes_SHARE_A_TIMESTAMP` (FOLD) → **KEEP.** G6b σ 140 and 141, no E\* red.
- `test_console_posture::…test_an_OPEN_switch_shows_NO_episode` (FOLD) → **KEEP.** G6b σ 141, no E\* red.
- `test_console_posture::…test_the_LAST_BEAT_is_served_and_ABSENCE_is_a_VALUE` (FOLD) → **KEEP.** G4a σ 176 (`read_send_posture-c`), no E\* red in its record (`g4a/ledger.jsonl`).
- `test_console_posture::…test_a_campus_that_never_threw_its_switch_is_OPEN` → 0 σ. **DELETED** (row 11).
- `test_console_posture::…test_the_display_AGREES_with_the_fences_own_sql` → G4a σ 173 reddens it with E\* red (FL, the living loop's ONE_INCIDENT, EXPIRED_APOLOGY and LOOP_ENDS). By the rule it is not KEEP. **Left for another reason** (§4.5).

## 4. What the brief asked that I did not do, and why

1. **Two FOLDs not done because E cannot carry the moved assertion without changing its story.**
   - **`test_route::…test_the_target_state_comes_FROM_the_statespec_not_from_this_code`** (G2a:302; "routing lands the card exactly at the statespec's computed (base, resolve, protect)").
     - Neither named E observes a card at the instant of routing.
     - `test_living_loop`'s beat routes AND drafts in one beat, so protect has already moved on by the time its read runs (`test_living_loop.py:688-705` reads only `(base, resolve)`, and does so after the draft).
     - `test_console_holds::…LAST_obligation…` drives no routing at all.
   - **`test_criteria_expand::…test_THE_RULES_COME_FROM_THE_ONTOLOGY_NOT_FROM_THIS_MODULE`** (G2b:132; "the relations-reach-the-engine assertion").
     - FL's campus never walks a doubt margin. The sealed thresholds record `"doubt_expansion": {"doubt": false, "relations": null}` and `"rules_applied": []`; I measured this by a read-only probe that wrapped `assess_and_draft` (`scratchpad/4557/probe_fullloop.py`, output `probe_fullloop.json`).
     - So `adjacent_to.relations` is not consumed on E's path. Carrying it would mean adding a doubt walk to the incident.
   - T stays, green, in both cases.
2. **`test_workorder::…test_the_TIMESTAMP_survives_any_DateStyle` not folded** (G2a:764; "the packet's `received_at` is the Z-form stamp under EACH of the four DateStyles").
   - The named E is `test_living_loop`, whose story is "no organ call after intake, every machine act inside a worker beat" (`test_full_loop_rehearsal.py` docstring).
   - A four-DateStyle sweep would need a direct `compose_packet` call under altered session settings inside that journey. T stays.
3. **`test_workorder::…test_a_STRANDED_pre_crossing_row_is_COUNTED_and_never_REDRAFTED` left.**
   - G2a:613 disposes it "FOLD-or-DELETE" and names neither the assertion that moves nor whether T asserts anything E does not.
   - Choosing between the two would be a reading of my own.
4. **`test_route::…test_the_literal_is_READ_from_the_statespec_not_chosen_here` left: the condition is not established.**
   - G2a:296 makes it wait "on 4542's σ of `REFINEMENT`".
   - G2b's REFINEMENT σ 082–086 ran only `test_assignment` and `test_statespec` (`4542/ledger2.jsonl`, the A-phase module lists). None of them ever ran `test_route`.
   - I ran σ 082 against it as **information only**. The result was `Ran 1 test … / OK`, restored OK.
   - T pins `_literal("manual_route")` and `_literal("routing_exception")`, and no σ in any ledger moves either of those refinements. So "nothing caught" here is an absence of the right σ, not a measurement. It needs a REFINEMENT σ of `manual_route` or `routing_exception`, then E\*.
5. **`test_console_posture::…test_the_display_AGREES_with_the_fences_own_sql` left, although by the letter the rule deletes it** (G3a:281; G4a σ 173 reddens it with E\* red).
   - Product code names it as the witness of that exact agreement. `packages/spine/api/console_api.py:378-382` reads: *"`test_console_posture.py::test_the_display_AGREES_with_the_fences_own_sql` reads the fence's SQL out of `notify/send.py` and holds the two together."*
   - Deleting it would leave that docstring false. No report line authorises editing product code, so I left the test.
   - **Recommendation for the orchestrator:** delete it together with a one-line docstring change that names the E\* that catch σ 173, as one authorised act.
6. **G3a's own "nothing caught" rests on its lost ledger.**
   - For rows 11–13 I re-derived against the surviving G6, G4a, G3b and G2 ledgers only. I did not re-run G3a's 138 σ. G3a's open item 3 asks for a re-run of the σ that *decided* its E-naming rows (C16, C26, C27, D44/D45, F5).
   - I re-made C16, C26 and C27, which decide rows 15–17 (§6.3). D44/D45 decide `AN_UNCHANGED_EPOCH` (KEEP by PR-17) and `under_cap` (KEEP), and F5 decides the five FOLDs (all KEEP). None of those drives an act here, so I did not re-run them.
7. **The σ diffs I re-created because the originals are lost.**
   - G5's σ 007, 008 and 034 come from the appendix rows (G5 appendix: "interior node children swapped", "a one-leaf root re-hashed instead of the leaf itself", "row_hash no longer chains prev").
   - G3a's C16, C26 and C27 come from G3a §2a's text.
   - Each is one hunk, kept at `scratchpad/4557/sigma/*.diff`. They are my reading of each report's sentence, not the investigators' bytes.
8. **Where a fold's red came from.** The brief asks for E red after the fold and green after the restore, and that holds for every fold (§6). In 6 of the 13 fold-σ runs, E went red at a pre-existing assertion or crash before reaching the moved assertion; the moved assertion is then carried but not itself shown biting on that σ:
   - σ 042 → E red at `test_console_holds.py:888` (`200 != 409`);
   - G2b 198 and 279 → the existing count at `test_full_loop_rehearsal.py:629`;
   - G2b 278 and 177 → an error inside `assess_and_draft` (`:624`);
   - G5 007 and 008 → the CLI's `RED [merkle]` at `test_third_party_verifier.py:779`.

   In the other runs E went red at the moved assertion itself:
   - G2b 206 and 166 → `:661` (reason refs);
   - G2b 280, 200 and 188 → `:667` (high_need);
   - G6a S51 → `:560`, which is ⓪.

   G5 said this of σ 007/008 in advance: its fold guards the CLI's `merkle_root`, which no G5 σ touches.
9. **Report location.** Mid-session the harness named a new scratchpad (`…/383a960a-…/scratchpad`). I kept my scratch under `…/546409d0-…/scratchpad/4557/` and wrote this report where the brief names it.
10. **Not done because not asked:** no `exchange/CHECKER_CHANGES.md` entry, no digest line, no doors. **Capability ledger:** none of the 29 removed test names appears in `exchange/CAPABILITY_LEDGER.md`: `git grep -l <name>`, run for each name, printed no ledger path. So **I propose no row text**. `test_capability_ledger` is green after the batch (§5).

## 5. The folds — what moved where

- **Into `test_full_loop_rehearsal::…ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`, at ③** (after `recipient_count == 4`; +55 lines). One comment block names the nine folded tests by their full names. The block then asserts three things.
  - (a) The sealed snapshot keeps its card and tenant binding (`CARD_BINDING`).
  - (b) Each person's sealed `reason_refs` equals their own membership row, plus WREN's declaration row after it, in person order. That covers `ONE_PERSON_REACHED_TWICE`, `A_PERSON_IS_ONE_PERSON…` (reasons and count), `EVERY_REASON_SURVIVES…` (every reason, in order), `A_TIED_SORT_KEY…` (each reason carries its own reference) and `DEDUPE_PUTS…` (the reasons stay).
  - (c) `high_need` is `[False, False, False, True]`, the negative leg of `HIGH_NEED_SURVIVES…`.
  - (d) The sealed `impact.assessed` payload is pinned field by field, including `coverage_gap: ["registration","role"]`. That carries `DEDUPE_PRESERVES…`'s field-by-field carry, and the coverage-gap legs of `THE_UNION_ADDS…` and `DEDUPE_PUTS…`.
  - A `ponytail:` line names the ceiling: WREN is reached twice through ONE entity by two sources, so the several-entities shape of the dedupe fold is not walked.
  - Every added SELECT carries a `tenant_id = %s` predicate except the one on `spine.ontology_types`, which is a release table.
- **Into the same E, at a new ⓪** (+15 lines): the count of the ontology's edge types that carry no `expands` law must be 0, with `test_routings_edge_set_is_DERIVABLE…`'s own message, verbatim. The comment names the folded test.
- **Into `test_console_holds::Holds.test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED`** (+8 lines): after the 409, `self._staged(card) == []`, meaning the refused act staged no event. This is `test_the_card_MOVE_and_its_EVENT_are_atomic`'s assertion, and the comment names it. The sibling `test_atomicity_holds_in_the_OTHER_statement_order_too`'s docstring said "the test above". I appended one dated paragraph saying where that leg went; no existing words were changed.
- **Into `test_third_party_verifier::TheStandaloneVerifier.test_z_the_UNTAMPERED_bundle_is_GREEN`** (+18 lines, and `cli` added to the existing `test_tsa_charter` import): the RFC 6962 known answers for n = 1…5, asserted against the stranger's OWN `merkle_root` (`cli`, the in-process load `test_tsa_charter` already makes). The comment names the folded test.
- **Housekeeping** (none weakens a kept test):
  - `test_proof_merkle`, `test_graph_release`, `test_console_posture` and `test_notify_compose` each had a section header that announced a deleted test. I added a dated pointer line under each header.
  - I removed two imports that only deleted tests used (`_assert_lawful_threshold` and `_assert_no_free_prose` in `test_criteria_seal`; `snapshot_commitment` in `test_notify_compose`), and one helper (`_reference_sites` in `test_tranche_stop_law`).
  - The AST scan that found these (`python3 -` over `git show HEAD:<f>` against the working bytes) prints no newly unused name after the cleanup.
  - The strengthened assertion carries a 4-line comment explaining the word.

## 6. Evidence

### 6.1 Every touched module and every E module, before and after
Run with `python3 scratchpad/4557/runmods.py <label> <modules…>`: one module per process, `python3 -m unittest packages.spine.tests.<m>` from the worktree root, `SPINE_TEST_WORKER=4557`. Before = the tip's bytes (`runs/before/*.log`, `before.out`); after = the committed bytes (`runs/after/*.log`, `after.out`, `EXIT=0`). Verbatim:

| module | before | after |
|---|---|---|
| test_criteria_declared | `Ran 26 tests in 17.526s / OK` | `Ran 24 tests in 25.118s / OK` |
| test_criteria_dedupe | `Ran 16 tests in 0.001s / OK` | `Ran 9 tests in 0.000s / OK` |
| test_criteria_expand | `Ran 28 tests in 34.356s / OK` | `Ran 27 tests in 39.507s / OK` |
| test_criteria_people | `Ran 25 tests in 17.644s / OK` | `Ran 23 tests in 18.154s / OK` |
| test_criteria_seal | `Ran 36 tests in 17.304s / OK` | `Ran 34 tests in 21.304s / OK` |
| test_adapter_sources | `Ran 17 tests in 0.024s / OK` | `Ran 16 tests in 0.024s / OK` |
| test_tranche_stop_law | `Ran 42 tests in 0.048s / OK` | `Ran 40 tests in 0.038s / OK` |
| test_graph_release | `Ran 24 tests in 16.273s / OK` | `Ran 22 tests in 17.317s / OK` |
| test_proof_chain | `Ran 2 tests in 16.748s / OK` | `Ran 1 test in 18.434s / OK` |
| test_proof_merkle | `Ran 2 tests in 18.068s / OK` | `Ran 1 test in 17.145s / OK` |
| test_console_posture | `Ran 11 tests in 16.375s / OK` | `Ran 10 tests in 21.804s / OK` |
| test_freeze | `Ran 14 tests in 16.670s / OK` | `Ran 13 tests in 19.533s / OK` |
| test_notify_compose | `Ran 24 tests in 33.238s / OK` | `Ran 20 tests in 34.675s / OK` |
| test_q34_q35 | `Ran 3 tests in 17.715s / OK` | `Ran 2 tests in 17.378s / OK` |
| test_route | `Ran 30 tests in 56.367s / OK` | `Ran 29 tests in 53.365s / OK` |
| test_workorder | `Ran 75 tests in 22.627s / OK` | `Ran 75 tests in 19.668s / OK` |
| test_campus_window | `Ran 6 tests in 18.304s / OK` | `Ran 6 tests in 16.103s / OK` |
| **E** test_full_loop_rehearsal | `Ran 1 test in 20.169s / OK` | `Ran 1 test in 17.993s / OK` |
| **E** test_console_holds | `Ran 27 tests in 22.345s / OK` | `Ran 27 tests in 21.106s / OK` |
| **E** test_living_loop | `Ran 20 tests in 38.126s / OK` | `Ran 20 tests in 35.844s / OK` |
| **E** test_third_party_verifier | `Ran 21 tests in 30.631s / OK` | `Ran 21 tests in 29.282s / OK` |
| **E** test_console_reject | `Ran 14 tests in 18.461s / OK` | `Ran 14 tests in 19.115s / OK` |
| test_capability_ledger | `Ran 3 tests in 0.572s / OK` | `Ran 3 tests in 0.558s / OK` |
| test_suite_integrity | `Ran 6 tests in 27.833s / OK` | `Ran 6 tests in 28.152s / OK` |
| test_tenancy_guard | `Ran 11 tests in 17.910s / OK` | `Ran 11 tests in 18.583s / OK` |
| test_archmap | `Ran 13 tests in 4.436s / OK` | `Ran 13 tests in 4.797s / OK` |

I also ran `test_tenancy_guard` and `test_suite_integrity` because the folds add SELECT statements. They are in test files, which the guard skips (`test_tenancy_guard.py:566`, `"/tests/" in rel`), but I ran both regardless. Both are green.

### 6.2 The gate's shape, unchanged
- `scratchpad/4557/shards.py` imports `evals/statespec_shards.py` and calls `discover()`, `partition(m, 6)` and `check_complete`, never `main`. It was run from the worktree root.
  - Before: `modules 129 | shards [22, 22, 22, 21, 21, 21] | check_complete problems [] | sha16 c1efd675d8ad4feb`.
  - After: `modules 129 | shards [22, 22, 22, 21, 21, 21] | check_complete problems [] | sha16 c1efd675d8ad4feb`.
  - The sha16 is the sha256 of the newline-joined module list.
- `python3 tools/archmap.py --check`, before and after: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (rc 0 both times).

### 6.3 Red-first, on these bytes

**The runner.** `scratchpad/4557/sigrun.py <label> <diff> <tests…>` does the following, in order:
1. records the sha256/16 of the target file;
2. `git apply <diff>`;
3. runs each test (`python3 -m unittest …`, worker 4557);
4. `git checkout -- <file>`;
5. checks the file's sha256/16 again.

The run list is `scratchpad/4557/redfirst.sh`; the output is `redfirst.out` (verbatim lines, abridged to verdict + failure site + message head). **Every restore printed `RESTORED-OK`.**

**Restores, file by file:**

| file | sha256/16 before and after restore |
|---|---|
| `route/apply.py` | `0bfd1c908fae178e` |
| `criteria/people.py` | `2e243784c103a2cf` |
| `db/migrations/0005_releases.sql` | `af116937959cdf5b` |
| `store/merkle.py` | `23d7b7a6004f3ed8` |
| `window.py` | `9196d626e9eb813b` |
| `store/fold.py` | `ede317e4306685c7` |
| `notify/lifecycle.py` | `17caee40a7731f1b` |
| `notify/compose.py` | `0166ab18ec259534` |
| `statespec/model.py` | `cfaf4f49e15c272f` |

**FOLDs: E red with σ applied, after the fold.** The σ diffs are the investigators' own (`4541/sigma`, `4542/sigma/<id>/<id>.diff`, `4538/sigma`), except G5 007/008, which I re-created (§4.7).
- σ G2a-042 → `test_console_holds…still_REFUSED`: `Ran 1 test in 17.239s / FAILED (failures=1)` at `:888`, `AssertionError: 200 != 409`.
- G2b-198 → FL: `FAILED (failures=1)` at `:629`, `1 != 4 : the audience is not the hall's four residents`.
- G2b-206 → FL: `FAILED (failures=1)` at `:661`. The folded reason-refs assertion fired: `Lists differ … [...'…593c64866eeb']] != [[…, 'd51c4c8a-…']]`.
- G2b-278 → FL: `FAILED (errors=1)` at `:624`, `ValueError: the graph release is missing …`.
- G2b-279 → FL: `FAILED (failures=1)` at `:629`, `1 != 4`.
- G2b-280 → FL: `FAILED (failures=1)` at `:667`. The folded high-need assertion fired: `[True, True, True, True] != [False, False, False, True]`.
- G2b-200 → FL: `FAILED (failures=1)` at `:667`, `[False, False, False, False] != [False, False, False, True]`.
- G2b-166 → FL: `FAILED (failures=1)` at `:661`. The folded reason-refs assertion fired: `[[''], [''], [''], ['', …]] != […]`.
- G2b-177 → FL: `FAILED (errors=1)` at `:624`, `ValueError: this audience names no card and no tenant …`.
- G6a-S51 → FL: `FAILED (failures=1)` at `:560`. The folded ⓪ fired: `1 != 0 : an edge type carries NO \`expands\` law …`.
- G5-007 (re-created) → `test_z_the_UNTAMPERED_bundle_is_GREEN`: `FAILED (failures=1)` at `:779`, `RED [merkle]: … no checkpoint carries this card's recomputed Merkle root`.
- G5-008 (re-created) → the same test: `FAILED (failures=1)` at `:779`, the same message.

**E green after every restore.** §6.1's after-run shows all five E modules OK. The fold runs printed `test_full_loop_rehearsal: Ran 1 test in 18.728s / OK`, `…still_REFUSED: Ran 1 test in 16.461s / OK` and `test_third_party_verifier: Ran 21 tests in 29.662s / OK` (`runs/fold_green/`).

**STRENGTHEN.**
- σ G2a-083 → the strengthened test: `Ran 1 test in 18.649s / FAILED (failures=1)` at `test_campus_window.py:132`, `'no timezone' not found in "the tenant's timezone None is not an IANA zone …"`.
- Contrast, the tip's bytes of the same test under σ 083, run from a scratch copy (`scratchpad/4557/contrast.py`): `Ran 1 test in 17.554s / OK`. This reproduces G2a's finding (G2a:139).
- Clean tree: `test_campus_window: Ran 6 tests … / OK`.

**DELETE samples: the σ the report names still reddens the named E.** Six rows, five σ runs:
- Row 1, G2b-188 → FL: `FAILED (failures=1)` at `:667`, `[False, False, False, False] != [False, False, False, True]`.
- Row 2, G2b-279 → FL: as above, `1 != 4`.
- Rows 3–4, G2b-210 → FL: `FAILED (errors=1)` at `:624`, `ValueError: threshold 'doubt_expansion_ceiling' is shaped like a \`not_consumed()\` declaration …`.
- Row 10, G5-034 (re-created) → `test_third_party_verifier`: `Ran 21 tests in 29.978s / FAILED (failures=17)`, including `…pinned_head_that_MATCHES_the_chain_is_GREEN` and `…UNANCHORED…`.
- Row 14, G3b-115 → `test_living_loop…EXPIRED_APOLOGY…`: `FAILED (failures=1)` at `:1322`, `0 != 1 : the fixture's own premise is gone …`; and `…ONE_INCIDENT…`: `FAILED (failures=1)` at `:908`.

**G3a's open item 3: the deciding σ re-made before its three compose deletions** (`scratchpad/4557/g3a_resigma.py`, `g3a_resigma.out`). T was run from `origin/main`'s bytes (a scratch copy) and E from the branch:
- C16 → T `…NEEDS_AN_ASSESSMENT_TO_BIND`: `Ran 1 test in 16.916s / FAILED (errors=1)`, `TypeError: 'NoneType' object is not subscriptable`. E `test_console_reject…CANNOT_COUNT_can_still_be_REFUSED`: `Ran 1 test in 18.262s / FAILED (errors=1)`, same error.
- C26 → T `…BINDS_THE_CURRENT…`: `FAILED (failures=1)`, `8 != 12 : the approval sealed the STALE count …`. E FL: `FAILED (failures=1)` at `:987`, `4 == 4 : the resident who moved out is still in the follow-up's audience …`.
- C27 → T `…COMPOSITION_BINDS…`: `FAILED (failures=1)`, `… the approval does not bind the …`. T `…BINDS_THE_CURRENT…`: `FAILED (failures=1)`, `… the digest binds a snapshot …`. E FL: `FAILED (failures=1)` at `:727`, `… the approval does not bind the …`.
- All three: `compose.py sha16 before=0166ab18ec259534 restored=0166ab18ec259534 RESTORED-OK`.

## 7. Files changed

All in `packages/spine/tests/`. Line counts from `git diff --numstat origin/main HEAD`; the sha256/16 is of the committed file.

| file | +/− | lines now | sha256 (16) |
|---|---|---:|---|
| `test_adapter_sources.py` | +0 / −7 | 523 | `399b88c54f75d39d` |
| `test_campus_window.py` | +5 / −1 | 136 | `9853c03d69afaac4` |
| `test_console_holds.py` | +8 / −2 | 1206 | `93a575b9d41c5b92` |
| `test_console_posture.py` | +2 / −8 | 416 | `975da14ae5094939` |
| `test_criteria_declared.py` | +0 / −50 | 669 | `6696fbeb08daae34` |
| `test_criteria_dedupe.py` | +0 / −118 | 168 | `e0991334c23bb342` |
| `test_criteria_expand.py` | +0 / −5 | 1079 | `a55f147791010c43` |
| `test_criteria_people.py` | +0 / −82 | 689 | `6f31aee5e93cbc54` |
| `test_criteria_seal.py` | +1 / −54 | 1015 | `ac35da498d484bcc` |
| `test_freeze.py` | +0 / −23 | 564 | `052717b6a491175b` |
| `test_full_loop_rehearsal.py` | +70 / −0 | 1118 | `7000971084b5afc2` |
| `test_graph_release.py` | +2 / −80 | 747 | `9c65046f0fe930a7` |
| `test_notify_compose.py` | +2 / −105 | 970 | `e5a2539c510a1315` |
| `test_proof_chain.py` | +0 / −59 | 266 | `a7f2ddd46961d26c` |
| `test_proof_merkle.py` | +4 / −18 | 210 | `6a27c589874f4430` |
| `test_q34_q35.py` | +0 / −13 | 190 | `050e8d939dd425dc` |
| `test_route.py` | +5 / −20 | 864 | `d5855e27c5f3451d` |
| `test_third_party_verifier.py` | +19 / −1 | 823 | `6bfd0d015c577ff5` |
| `test_tranche_stop_law.py` | +0 / −64 | 779 | `775d10a1745df591` |

**19 files, +118 / −710.** No product file, no migration and no sealed path is changed.

## 8. Open concerns

1. **Landing beside the other batch makers.** `claude/batch-console-4556` (G4b folds into `test_console_holds` and into this same FL) and `claude/batch-notify-4554` (G3b) may edit the same E files. This branch edits `test_console_holds.py` (one method) and `test_full_loop_rehearsal.py` (⓪ and ③). The first to land may leave the others textually conflicting; per §3.20, re-cut rather than force.
2. **One E carries ten folds.** G2b §4 item 3 warned about this. FL now pins the sealed audience's traces and the whole `impact.assessed` payload. Any lawful change to what ③ seals now moves FL, the same way its `SEALED_CHAIN` pin already does.
3. **The six rows left in §4.1–4.5 need an orchestrator's act or a new measurement:**
   - FOLD-into-E is impossible for three: target_state, TIMESTAMP and RULES_COME. Keep them, or DELETE naming E, which is a reading for the hand.
   - STRANDED needs a FOLD/DELETE choice.
   - literal_is_READ needs a REFINEMENT σ of the literals it pins.
   - display_AGREES needs deletion together with a docstring edit.
4. **The G2a finding survives this batch.** The engine's own tenancy refusal (`route/apply.py:306`, σ 045) has no witness (G2a §3). It is untouched here; it is a maker's unit, not a deletion.
5. **Re-created σ.** The G5 007/008/034 and G3a C16/C26/C27 diffs are my renderings of the reports' one-line descriptions (§4.7). A door should read them (`scratchpad/4557/sigma/`) before trusting §6.3's lines that rest on them.

## 9. Cost

- **Tokens:** ≈ 560,000, from this session's counter (15,000,000 at the start of this agent → 14,440,000 at this writing, read from the context counter). This is not a measured billing figure.
- **Tool uses:** about 115, counted by hand from this session. Treat this as an estimate.
- **Wall time:** 17:02:58Z → 17:57Z, about 55 minutes (`date -u` at the start and at the write).
- **Machine time** (serial, one worker, from the runners' per-module seconds): the before-run 26 modules ≈ 9.5 min; the after-run ≈ 9.5 min; red-first 17 σ runs + 3 G3a re-runs + 2 information runs + 1 fold-green pass ≈ 12 min.
- **Agents spawned:** none.
- **Deliberately not delegated:** everything, because the brief forbids it.

Report path: /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/batch-engine-MAKER-4557.md
