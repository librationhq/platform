*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# DOOR 4651 — independent stopped-beat observer

**REFUSED at exact source e956e6bea110c7aca1cac93701923a1b8abb0d2f.** One independently reproduced P1 correctness defect remains: C2 startup accounting spends pre-expectation time when a NULL observation interval straddles `expected_since`. The existing 34 observer/integrity/map tests and 42 unchanged health/posture tests pass, but do not cover that transition. The separate all-five check also refuses all five source commits for missing Landing-Basis trailers. This is not SAFE, production readiness, an E* admission or a landing approval. G-J4-c remains RED.

## A1 — P1: startup grace includes time before the configured expectation

Source: `packages/spine/operations/beat_watch.py`, evaluate's `active and same` NULL coverage accumulation (lines 409–414 at this source). The current sample being active suffices to add `sample.mono_start - previous.mono_end` in full. The previous NULL sample may have occurred before the configured expectation. The later OR against accumulated NULL coverage then overrides the correct, shorter source-clock elapsed grace.

Independent ordinary pure-input reproduction, using the existing BeatWatchDecisions sample/config helper and the actual evaluator, without source or clock modification:

- Expected-since is base+500 seconds; startup grace is 10 seconds.
- First readable NULL sample: DB time base+100; monotonic bracket 0 to 0.01. Expectation has not started.
- Second readable NULL sample: DB time base+501; monotonic bracket 401 to 401.01. The clocks agree and only 1 second of the expectation has elapsed.
- Actual decision: `no_first_completion_observed`, `clock_consistent=true`, `startup_timing=source_clock_anchor`; accumulated `null_observed_seconds=400.99`.
- Required: no startup incident yet. A later sample after actual grace should still produce the incident.

This is an accepted configuration/input shape, not malformed data or a new fault mechanism. A normal configured cadence can straddle expectation; the long interval makes the arithmetic falsifiable without changing any clock. The existing future-expectation test keeps both samples before expectation and therefore misses this transition. The report and source contract's claim that a future expectation does not spend startup grace is too broad for these bytes.

Evidence: `/private/tmp/door4651-bylh1i3w/startup-straddle.json`, reproduced during this review against e956e6b. A reusable reconstruction is saved in `reproduce-startup-straddle.py` beside it; its final desired assertion documents the missing check. The observed output, rather than a claimed run of that later saved assertion, is the evidence. I made no cure. Maker should retain a meaningful red regression, exclude pre-expectation coverage conservatively, and prove the later positive grace-expired case. Root received this refusal before source release.

## A2 — source landing check refuses, accurately

Command: `PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD` in the assigned checkout.

Actual exit 1, check 3 REFUSED: each of e956e6b, 69480ed, 627f6cf, 7571a5a and 6bc50cd has Co-Authored-By and Codex-Session parsed contiguously, but lacks Landing-Basis. Sealed-set, append-only, digest and person-data components passed. This matches the maker's disclosed source-only posture; it is not a green all-five or permission to hide the refusal. All-five output is reproduced whole below. Future landing authority and the appropriate source correction/cut are the accountable hand's responsibility, preserving history.

## Scope, source, orientation and read account

Independent ordinary checker4651; no work in this unit was built by me. T2 operational measurement near truth/authority cliffs, fictional local development only; report-only and no source edits. No subagents spawned. Sole source checkout was `~/.codex/worktrees/percard-sort-door/Libration AI Platform`; base ac26388c7d8173a6d0942dbbfb351a58ace913b3, final source e956e6bea110c7aca1cac93701923a1b8abb0d2f on codex/stopped-beat-watch. Initial and final status were empty. The five source commits and branch history were preserved. Temporary detached selection of 6bc50cd for the authorized absent-module red was enclosed in finally restoration; final checks ran only after restoring e956e6b. No fetch/push/PR/merge or other external action occurred.

Card first; START_HERE and Codex adapter read, with relevant handoff walls and doctrine. Exact pin output:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/percard-sort-door/Libration AI Platform/1_Vision.md
```

THE LAWS held: report-only, fictional data, no canon/vault edit, no hold-close reproduction, evidence rather than assertions and append-only history. No vault, .env, sheets, founder/sealed lanes, dossier or answer corpus was opened. No session status or recursive report search ran. Overlarge initial combined reads of handoff/design text were replaced by targeted reads of the load-bearing missing portions; no conclusion rests on omitted output.

Read full 899-line maker4650 report; full plan4644; full independent review4649 including C1–C6; saved maker4650 brief; pre-code contract plus refinements; targeted complete five PR-32 fields. Read all six new source/doc files and the complete architecture-map diff (the seventh changed path), original mark/tenant sources and unchanged DB fixture. Parsed complete maker companion JSON records and compared primary split artifacts byte-equivalent as JSON to their parent record; accepted payloads and receipts matched independent receiver entries. Maker data remain maker claims; my separate runtime records below are independently generated.

Exact numstat matched the maker:

```text
45  2 ARCHITECTURE_MAP.md
193 0 infra/BEAT_WATCH.md
1   0 packages/spine/operations/__init__.py
82  0 packages/spine/operations/alert_port.py
605 0 packages/spine/operations/beat_watch.py
113 0 packages/spine/tests/beat_watch_receiver.py
501 0 packages/spine/tests/test_beat_watch.py
```

Only ARCHITECTURE_MAP.md existed at base. Independent diff comparison was empty for worker, tenancy, console posture/API/app, paging, DB tree, web tree, Dockerfile, package manifest, infra cloudwatch/fargate/gate, existing health/posture/integrity/map tests, map generator, capability ledger and testing doctrine. `git diff --check base..head` was empty. All-five also confirms no sealed/never-open path edit. The map is byte-equal to regeneration. Current web/node_modules was never installed, changed or removed.

## C1–C6 source and runtime account

**C1: observed compliant within tested scope.** Recovery requires same source epoch, consistent sample pair, nonfuture mark newer than incident baseline, age strictly below stale, and no active incident reason. Larger-but-old/equal/future/regressed/changed-epoch controls refuse immediate recovery. Positive fresh-mark and reacquisition controls pass. Same fresh mark can be confirmed after reacquisition. Independent actual worker marks advanced and linked recovery was accepted. This is completion resumption, not organ/whole-system health.

**C2: REFUSED by A1.** Other implemented parts were witnessed: read brackets and clock bounds; source age separated from same-run unchanged time; unreadability clears continuity; new run starts fresh monotonic timing and labels gap; raw prior origins do not cross runs. Startup/attempt history persists, restart does not regrant attempts and uses bounded retry delay. Existing equality/old mark/clock/gap/startup-restart tests pass. However those positives do not cure pre-expectation interval accounting.

**C3: observed compliant within stated limits.** `configured_generation` is a label in config snapshots, distinct from returned tenant/mark/time. Source epoch includes expectation and full policy. Run config changes append explicit events. Disablement does not recover; generation change retains the old episode with suspended_configuration_changed. The source knowingly has no administrative retirement/migration path for that episode; a retired epoch can leave it unresolved indefinitely. That limit is disclosed and no production completeness follows.

**C4: observed compliant in source and ordinary controls.** One current open episode; immutable logical opening/recovery IDs; distinct attempt IDs; ordered pending message history. Observation, episode and intent commit together, attempt-start commits before I/O, result follows. Started-without-terminal derives unknown. Actual receiver independently commits exact canonical message before receipt, returns same receipt for same ID/payload and refuses changed payload. Adapter validates receipt/message/episode/receiver/boundary/digest identities. Opening acceptance precedes recovery dispatch; cap/exhausted opening retains recovery debt. Unknown fixture is explicitly a journal/port fixture, not a second actual worker story. No exactly-once or human acknowledgement is claimed.

**C5: observed compliant within host/local limits.** Explicit exclusive init; mode=rw runtime and mode=ro fresh readers; stable lifetime flock inode never unlinked; FULL short SQLite transactions; required-state and singleton refusal independently pass. Source ordering prevents submission without persisted intent and leaves unknown after a failed terminal write. No new destructive storage fault was injected; the latter is a source-level conclusion, not a witnessed host-failure recovery. Reader output is historical and cannot prove an observer is currently present. Single-host/path and unbounded-journal limits remain.

**C6: observed compliant within bounded fictional scope.** Explicit observation_only or fictional_local selection; complete policy; numeric-address DB seam with explicit read-only options, tenant guard and predicate; single query returns tenant/mark/DB time. Only AF_UNIX submission exists, with bounded I/O and receipt parsing; no real URL/provider/plugin path. Standing/finite/once share one loop and child processes finished naturally. Run budget does not preempt in-flight operations or large historical backlog. DB tests use isolated fictional superuser harness; deployment least privilege is not proved.

## Independent runtime evidence

All test invocations used PYTHONDONTWRITEBYTECODE=1 and SPINE_TEST_WORKER=4651. Fixture observer/receiver labels and temporary-directory prefix still contain 4650 because the unchanged tests hardcode fictional labels; the actual allocated DB/container/port were worker4651 (port 10152), and each test directory was fresh. They did not use maker4650's resources. Interpreter Python 3.14.3, SQLite 3.53.4, psycopg 3.3.4, Darwin host; no CI/Linux/image compatibility claim.

Initial test commit 6bc50cd: one process test failed on absent `packages.spine.operations`, exit 1, 15.269 seconds. Final exact e956e6b: 34 tests passed in 89.101 seconds (15 observer + 6 unchanged SuiteIntegrity + 13 unchanged map). The 42 unchanged health/posture tests passed in 31.832 seconds (31 health/packaging + 11 posture). Map check exit 0; diffcheck empty. No web suite was rerun because there are no web bytes changed; maker's 33 rendering checks remain its evidence. No full oracle, CI, instrument admission/register or gate run was claimed.

Separate independent artifact root: `/private/tmp/door4651-bylh1i3w/`. Commands/actual exits are in commands.json; full outputs red.txt, final.txt, boundaries.txt, map.txt and all-five.txt. The saved runner `/private/tmp/door4651_run.py` records the exact temporary-source selection and restoration flow. The primary records under artifacts/ contain the complete fresh reader exports, independent receiver readbacks, exact policy and all child argv/stdout/stderr/exits.

**Primary actual chain:** first independently read mark `2026-09-28T01:55:14.252457+00:00`; fresh mark `2026-09-28T01:55:18.577918+00:00`. Both came from actual unchanged worker --once processes, never direct mark UPDATE. The initial finite observer ended with exactly one completion_resumed episode; restart left that history and created a second distinct episode. Final export has 2 runs, 58 observations, 2 episodes and 3 accepted messages. Opening/recovery/second opening each required 2 attempts after ordinary typed refusal. The 27 primary child records all have exit 0. Every accepted exact payload/receipt equals the independently exported receiver record.

**Continued control:** 8 strictly advancing independent real-worker marks; 29 observations in one observer run, no episodes/messages; 11 child records, all exit 0. Thus the primary cannot pass by alarming every tenant.

**Unavailable/singleton:** unreadable source remains not-read, one source-observation-unavailable episode, independent receiver acceptance; second observer exit 4, all other child exits 0. **Unknown/order/exhaustion:** started-without-result and typed unknown persist; same-ID acceptance occurs before recovery; later opening reaches 4 attempts/exhausted, associated recovery blocked with 0 attempts. Exact result shapes and identities are in artifact-summary.json and complete artifacts.

## Resources, limitations and handback

worker4651 absence was checked before acquisition. Docker socket access initially had ordinary sandbox permission denial; the normal require_escalated request succeeded. There was no automatic approval rejection, workaround, network fault or alternate worker. Primary fixtures register cleanup before acquisition and use finite natural process exits. The unchanged health/posture suite left its owned worker4651 DB container at completion; the first resources.txt honestly records it. I then called the existing stop_db for that exact assigned identity only (container plus its anonymous volume), and resources-after-owned-cleanup.txt is empty. This correction is retained, not overwritten as if the initial closure had been clean. All observer state/socket directories in the four saved runtime artifacts were absent after their registered cleanup. Temporary evidence files remain deliberately. A sandboxed generic process-list read was denied; I did not retry it, and child-return records rather than host-global process inventory support finite closure.

Exact final source was restored clean at e956e6b on codex/stopped-beat-watch and released to root before any maker cure. No source/metadata/register/canon changes were made. No worktree was created; no dependency was installed; no external transport/real person/credential/deployment/grant or held verifier/helper probe occurred. No process is left armed by me. The next action is maker cure of A1, then a same-checker recheck and truthful handling of A2 under the required instrument/register/gate/landing ceremony. The separate bypass review is not this review and is not adopted here.

No production supervisor/schedule/check-in/deadline, persistent volume ownership, real receiver/operator/subscriber/device/human acknowledgement, host/region durability, clock guarantee, large-history capacity or full deployed mechanism has been verified. Configured generation does not identify the writer. A source revert must retain all historical journals/receipts. G-J4-c remains RED; no E* or capability state is changed.

**Explicit stop:** ordinary review completed with REFUSED. Source and resources released; no cure performed by checker.

## Complete independent output: red

```text
test_real_stopped_worker_receipt_recovery_restart_second_episode (packages.spine.tests.test_beat_watch.BeatWatchProcesses.test_real_stopped_worker_receipt_recovery_restart_second_episode) ... FAIL

======================================================================
FAIL: test_real_stopped_worker_receipt_recovery_restart_second_episode (packages.spine.tests.test_beat_watch.BeatWatchProcesses.test_real_stopped_worker_receipt_recovery_restart_second_episode)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_beat_watch.py", line 128, in test_real_stopped_worker_receipt_recovery_restart_second_episode
    self.observer('init')
    ~~~~~~~~~~~~~^^^^^^^^
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_beat_watch.py", line 83, in observer
    return self.run_child(ENTRY, command, '--config', self.config_path, *args, expected=expected)
           ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_beat_watch.py", line 65, in run_child
    self.assertEqual(p.returncode, expected, p.stderr)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 1 != 0 : /opt/homebrew/opt/python@3.14/bin/python3.14: Error while finding module specification for 'packages.spine.operations.beat_watch' (ModuleNotFoundError: No module named 'packages.spine.operations')


----------------------------------------------------------------------
Ran 1 test in 15.269s

FAILED (failures=1)

```

## Complete independent output: final

```text
test_expectation_in_future_does_not_spend_startup_grace (packages.spine.tests.test_beat_watch.BeatWatchDecisions.test_expectation_in_future_does_not_spend_startup_grace) ... ok
test_old_equal_future_regressed_and_epoch_change_never_recover (packages.spine.tests.test_beat_watch.BeatWatchDecisions.test_old_equal_future_regressed_and_epoch_change_never_recover) ... ok
test_reacquisition_can_confirm_same_fresh_mark_after_gap_or_clock_jump (packages.spine.tests.test_beat_watch.BeatWatchDecisions.test_reacquisition_can_confirm_same_fresh_mark_after_gap_or_clock_jump) ... ok
test_returned_null_after_completion_is_not_a_first_completion_alarm (packages.spine.tests.test_beat_watch.BeatWatchDecisions.test_returned_null_after_completion_is_not_a_first_completion_alarm) ... ok
test_stale_routes_require_corroboration_and_equality_is_stale (packages.spine.tests.test_beat_watch.BeatWatchDecisions.test_stale_routes_require_corroboration_and_equality_is_stale) ... ok
test_startup_observed_grace_survives_restart_without_renewal (packages.spine.tests.test_beat_watch.BeatWatchDecisions.test_startup_observed_grace_survives_restart_without_renewal) ... ok
test_unreadable_intervals_and_new_run_do_not_count_as_unchanged (packages.spine.tests.test_beat_watch.BeatWatchDecisions.test_unreadable_intervals_and_new_run_do_not_count_as_unchanged) ... ok
test_receipt_identity_validation_and_invalid_success_remain_unknown (packages.spine.tests.test_beat_watch.BeatWatchJournal.test_receipt_identity_validation_and_invalid_success_remain_unknown) ... ok
test_unavailable_episode_retains_nonnull_baseline_after_null_rebaseline (packages.spine.tests.test_beat_watch.BeatWatchJournal.test_unavailable_episode_retains_nonnull_baseline_after_null_rebaseline) ... ok
test_unknown_attempt_ordering_exhaustion_and_same_id_receiver_acceptance (packages.spine.tests.test_beat_watch.BeatWatchJournal.test_unknown_attempt_ordering_exhaustion_and_same_id_receiver_acceptance) ... ok
test_configuration_and_required_state_refuse_without_reinitializing (packages.spine.tests.test_beat_watch.BeatWatchLocalProcesses.test_configuration_and_required_state_refuse_without_reinitializing) ... ok
test_unreadable_source_receiver_and_singleton_are_independent (packages.spine.tests.test_beat_watch.BeatWatchLocalProcesses.test_unreadable_source_receiver_and_singleton_are_independent) ... ok
test_continued_real_beats_do_not_open_stale_episode (packages.spine.tests.test_beat_watch.BeatWatchProcesses.test_continued_real_beats_do_not_open_stale_episode) ... ok
test_null_disabled_expected_startup_and_missing_tenant_are_distinct (packages.spine.tests.test_beat_watch.BeatWatchProcesses.test_null_disabled_expected_startup_and_missing_tenant_are_distinct) ... ok
test_real_stopped_worker_receipt_recovery_restart_second_episode (packages.spine.tests.test_beat_watch.BeatWatchProcesses.test_real_stopped_worker_receipt_recovery_restart_second_episode) ... ok
test_NO_test_METHOD_is_DEFINED_TWICE (packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_NO_test_METHOD_is_DEFINED_TWICE)
**THE AXIS THE SET CONVERSION DROPPED — and it needs its own ... ok
test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL (packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL)
**v1.20 makes skipping an existing check a campaign P0, and ... ok
test_NO_test_is_STRUCTURALLY_UNREACHABLE (packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_NO_test_is_STRUCTURALLY_UNREACHABLE)
**A DEF THE LOADER CAN NEVER REACH, whatever its name.** ... ok
test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE (packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE)
**THE PROPERTY THAT MAKES THE SHARD COUNT IRRELEVANT TO STATE — ... ok
test_every_DEFINED_test_is_actually_COLLECTED (packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_every_DEFINED_test_is_actually_COLLECTED) ... ok
test_this_guard_can_actually_SEE_the_suite (packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_this_guard_can_actually_SEE_the_suite)
The reachability half. A glob that matched nothing, or a scan ... ok
test_a_refusal_is_this_modules_own_failure (packages.spine.tests.test_archmap.ArchitectureMapTest.test_a_refusal_is_this_modules_own_failure)
F7: a planted refused shape — a module that is a symlink out of ... ok
test_a_router_the_reader_cannot_resolve_is_listed (packages.spine.tests.test_archmap.ArchitectureMapTest.test_a_router_the_reader_cannot_resolve_is_listed)
F8b: a route whose receiver is not a name bound once, at module ... ok
test_an_openssl_run_through_a_name_is_seen (packages.spine.tests.test_archmap.ArchitectureMapTest.test_an_openssl_run_through_a_name_is_seen)
F9: an argument list headed by a name the module binds to an ... ok
test_an_unread_shape_is_listed_never_dropped (packages.spine.tests.test_archmap.ArchitectureMapTest.test_an_unread_shape_is_listed_never_dropped)
F8: every shape the header names as listed — route, router prefix, ... ok
test_every_read_goes_through_read (packages.spine.tests.test_archmap.ArchitectureMapTest.test_every_read_goes_through_read)
F3: `_read` is the only door. No `open(`, `.open(`, ... ok
test_no_read_or_process_escapes_at_run_time (packages.spine.tests.test_archmap.ArchitectureMapTest.test_no_read_or_process_escapes_at_run_time)
F3 at run time (door 4532 A10; door 4531 A2's residual): a fresh ... ok
test_only_the_explorer_is_imported (packages.spine.tests.test_archmap.ArchitectureMapTest.test_only_the_explorer_is_imported)
F5: a generation in a fresh interpreter imports no project module ... ok
test_read_resolves_before_it_opens (packages.spine.tests.test_archmap.ArchitectureMapTest.test_read_resolves_before_it_opens)
F3: `_read` resolves a path BEFORE it opens it. A `..` spelling ... ok
test_the_committed_map_is_the_tree (packages.spine.tests.test_archmap.ArchitectureMapTest.test_the_committed_map_is_the_tree)
F1: the committed bytes ARE a fresh regeneration, or RED. ... ok
test_the_generator_calls_no_clock (packages.spine.tests.test_archmap.ArchitectureMapTest.test_the_generator_calls_no_clock)
F4b: no clock in `tools/archmap.py` — no import of `datetime`, ... ok
test_the_generator_reads_only_its_walk (packages.spine.tests.test_archmap.ArchitectureMapTest.test_the_generator_reads_only_its_walk)
F3: every file read during a generation is inside the walk, and ... ok
test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp (packages.spine.tests.test_archmap.ArchitectureMapTest.test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp)
F4, by the map's own bytes. ... ok
test_the_teeth_run_the_generator_unpatched (packages.spine.tests.test_archmap.ArchitectureMapTest.test_the_teeth_run_the_generator_unpatched)
F3c: every function of the generator the teeth run is the tool's ... ok

----------------------------------------------------------------------
Ran 34 tests in 89.101s

OK

```

## Complete independent output: boundaries

```text
test_the_Dockerfiles_pins_MATCH_the_declared_dependencies (packages.spine.tests.test_health_seam.DockerfileDeclaration.test_the_Dockerfiles_pins_MATCH_the_declared_dependencies) ... ok
test_the_THREE_commands_ride_ONE_image (packages.spine.tests.test_health_seam.DockerfileDeclaration.test_the_THREE_commands_ride_ONE_image)
The runbook's whole reason for one image: *"what the API runs is ... ok
test_the_image_runs_as_NON_ROOT (packages.spine.tests.test_health_seam.DockerfileDeclaration.test_the_image_runs_as_NON_ROOT)
§III.1, verbatim: *"runs as non-root"*. Asserted on the file ... ok
test_the_test_only_dep_is_NOT_INSTALLED_in_the_image (packages.spine.tests.test_health_seam.DockerfileDeclaration.test_the_test_only_dep_is_NOT_INSTALLED_in_the_image)
Asserted on the INSTALLED PINS, not on the file's text: the ... ok
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_INVERTING_the_route_order_really_does_break_the_api (packages.spine.tests.test_health_seam.HealthSeam.test_INVERTING_the_route_order_really_does_break_the_api)
THE ORDERING ASSERTION, DRIVEN ON THIS APP. ... ok
test_NOTHING_registers_a_route_below_the_mount_call (packages.spine.tests.test_health_seam.HealthSeam.test_NOTHING_registers_a_route_below_the_mount_call)
`app.py`'s ordering, read out of `app.py` — and the second draft of ... ok
test_a_BLANK_key_is_unconfigured_not_configured (packages.spine.tests.test_health_seam.HealthSeam.test_a_BLANK_key_is_unconfigured_not_configured)
`_ingredients` strips before testing, and so must this: an env var ... ok
test_a_MALFORMED_notice_link_gets_the_shell_and_its_911_line (packages.spine.tests.test_health_seam.HealthSeam.test_a_MALFORMED_notice_link_gets_the_shell_and_its_911_line)
`/n/` is deliberately NOT a refused prefix. Nothing but a mangled ... ok
test_a_console_DEEP_LINK_serves_the_shell_and_not_a_404 (packages.spine.tests.test_health_seam.HealthSeam.test_a_console_DEEP_LINK_serves_the_shell_and_not_a_404)
`/console/cards/{id}` is resolved by TanStack Router in the ... ok
test_a_dead_database_is_a_LOUD_500_and_not_a_quiet_false (packages.spine.tests.test_health_seam.HealthSeam.test_a_dead_database_is_a_LOUD_500_and_not_a_quiet_false)
THE CEILING, DRIVEN. With the database gone, the operator gate ... ok
test_a_missing_TENANT_env_is_LOUD_and_not_a_database_outage (packages.spine.tests.test_health_seam.HealthSeam.test_a_missing_TENANT_env_is_LOUD_and_not_a_database_outage)
The narrow catch, driven. A deploy that forgot `SPINE_TENANT_ID` ... ok
test_a_missing_build_serves_the_api_and_NOT_a_fake_console (packages.spine.tests.test_health_seam.HealthSeam.test_a_missing_build_serves_the_api_and_NOT_a_fake_console)
CI's real state (`web/dist` is git-ignored) and any image whose ... ok
test_a_non_GET_miss_becomes_405_and_stays_JSON (packages.spine.tests.test_health_seam.HealthSeam.test_a_non_GET_miss_becomes_405_and_stays_JSON)
THE ONE EXTERNALLY-VISIBLE BEHAVIOUR CHANGE THIS MOUNT MAKES, ... ok
test_an_UNREACHABLE_database_reports_itself_and_does_not_guess (packages.spine.tests.test_health_seam.HealthSeam.test_an_UNREACHABLE_database_reports_itself_and_does_not_guess)
`db_reachable: false`, with every DB-derived fact `None` rather ... ok
test_healthz_LEAKS_NOTHING (packages.spine.tests.test_health_seam.HealthSeam.test_healthz_LEAKS_NOTHING)
THE WHOLE BODY, AS ONE VALUE. ... ok
test_healthz_answers_WITHOUT_a_session (packages.spine.tests.test_health_seam.HealthSeam.test_healthz_answers_WITHOUT_a_session) ... ok
test_healthz_answers_the_SAME_when_the_world_is_broken (packages.spine.tests.test_health_seam.HealthSeam.test_healthz_answers_the_SAME_when_the_world_is_broken)
It is a LIVENESS check, and this pins the claim its docstring ... ok
test_no_beat_ever_recorded_reads_as_ABSENT_and_not_as_zero (packages.spine.tests.test_health_seam.HealthSeam.test_no_beat_ever_recorded_reads_as_ABSENT_and_not_as_zero)
0098 seeds no default, deliberately, and a campus whose worker is ... ok
test_the_MACHINE_PREFIX_gate_cannot_be_bypassed_by_slashes_or_case (packages.spine.tests.test_health_seam.HealthSeam.test_the_MACHINE_PREFIX_gate_cannot_be_bypassed_by_slashes_or_case)
**A1 (the 5f073fb1 retro-door's live finding), DRIVEN — then ... ok
test_the_REAL_api_routes_are_untouched_by_the_mount (packages.spine.tests.test_health_seam.HealthSeam.test_the_REAL_api_routes_are_untouched_by_the_mount)
The other half of the same guarantee: the guard above must not have ... ok
test_the_beat_AGE_is_the_servers_own_subtraction (packages.spine.tests.test_health_seam.HealthSeam.test_the_beat_AGE_is_the_servers_own_subtraction) ... ok
test_the_beat_is_the_RAILS_OWN_READ_and_cannot_disagree (packages.spine.tests.test_health_seam.HealthSeam.test_the_beat_is_the_RAILS_OWN_READ_and_cannot_disagree)
The seat has two readouts of `spine.tenants.last_beat_at` — this ... ok
test_the_fallback_REFUSES_the_machine_prefixes (packages.spine.tests.test_health_seam.HealthSeam.test_the_fallback_REFUSES_the_machine_prefixes)
MEASURED BEFORE THIS WAS WRITTEN: with no guard, `GET /api/nope` ... ok
test_the_honest_picture_CARRIES_the_four_facts_with_a_session (packages.spine.tests.test_health_seam.HealthSeam.test_the_honest_picture_CARRIES_the_four_facts_with_a_session)
**"THE FOUR FACTS" IS THE RULING'S FOUR, AND THE ROUTE NOW CARRIES ... ok
test_the_honest_picture_REFUSES_without_a_session (packages.spine.tests.test_health_seam.HealthSeam.test_the_honest_picture_REFUSES_without_a_session)
THE LOAD-BEARING TEST IN THIS FILE. ... ok
test_the_members_notice_page_is_not_shadowed (packages.spine.tests.test_health_seam.HealthSeam.test_the_members_notice_page_is_not_shadowed)
`GET /n/{token}` is server-rendered onto a dying phone (E15.3). It ... ok
test_the_mind_does_NOT_read_the_legacy_constants_key_on_a_routed_campus (packages.spine.tests.test_health_seam.HealthSeam.test_the_mind_does_NOT_read_the_legacy_constants_key_on_a_routed_campus)
The drift this arc closes, driven from the other side: on a ... ok
test_the_mind_with_a_key_reads_CONFIGURED (packages.spine.tests.test_health_seam.HealthSeam.test_the_mind_with_a_key_reads_CONFIGURED)
The other half, and the drift guard: this sets ... ok
test_the_mind_with_no_key_reads_UNCONFIGURED_and_does_not_raise (packages.spine.tests.test_health_seam.HealthSeam.test_the_mind_with_no_key_reads_UNCONFIGURED_and_does_not_raise)
C3-1a's *"unconfigured honesty preserved until his funded key ... ok
test_the_mount_is_registered_exactly_once (packages.spine.tests.test_health_seam.HealthSeam.test_the_mount_is_registered_exactly_once)
**RE-GRADED (the A-pass, 2026-08-21). THE OLD EXPECTATION WAS THE ... ok
test_the_spend_breaker_reads_BOTH_ways_against_the_ratified_ceiling (packages.spine.tests.test_health_seam.HealthSeam.test_the_spend_breaker_reads_BOTH_ways_against_the_ratified_ceiling)
**THE REASON THIS FIELD SHIPPED AT ALL.** `spend_ceiling_reached` ... ok
test_a_FOREIGN_campus_freeze_does_not_close_THIS_campus (packages.spine.tests.test_console_posture.SendPostureTest.test_a_FOREIGN_campus_freeze_does_not_close_THIS_campus) ... ok
test_a_FOREIGN_campus_heartbeat_is_not_THIS_campuss (packages.spine.tests.test_console_posture.SendPostureTest.test_a_FOREIGN_campus_heartbeat_is_not_THIS_campuss)
The tenant predicate on the new statement, held the way ... ok
test_a_GLOBAL_freeze_is_reported_as_the_wider_truth (packages.spine.tests.test_console_posture.SendPostureTest.test_a_GLOBAL_freeze_is_reported_as_the_wider_truth) ... ok
test_a_MISSING_platform_row_reads_as_FROZEN (packages.spine.tests.test_console_posture.SendPostureTest.test_a_MISSING_platform_row_reads_as_FROZEN) ... ok
test_a_campus_freeze_carries_its_NAMED_HUMAN_and_REASON (packages.spine.tests.test_console_posture.SendPostureTest.test_a_campus_freeze_carries_its_NAMED_HUMAN_and_REASON) ... ok
test_a_campus_that_never_threw_its_switch_is_OPEN (packages.spine.tests.test_console_posture.SendPostureTest.test_a_campus_that_never_threw_its_switch_is_OPEN) ... ok
test_an_OPEN_switch_shows_NO_episode (packages.spine.tests.test_console_posture.SendPostureTest.test_an_OPEN_switch_shows_NO_episode) ... ok
test_an_UNATTRIBUTED_freeze_cannot_BE_MADE_at_all (packages.spine.tests.test_console_posture.SendPostureTest.test_an_UNATTRIBUTED_freeze_cannot_BE_MADE_at_all) ... ok
test_the_ATTRIBUTION_holds_when_episodes_SHARE_A_TIMESTAMP (packages.spine.tests.test_console_posture.SendPostureTest.test_the_ATTRIBUTION_holds_when_episodes_SHARE_A_TIMESTAMP) ... ok
test_the_LAST_BEAT_is_served_and_ABSENCE_is_a_VALUE (packages.spine.tests.test_console_posture.SendPostureTest.test_the_LAST_BEAT_is_served_and_ABSENCE_is_a_VALUE)
**A38's honest middle, ruled C3-4 (THE THIRD COUNCIL ... ok
test_the_display_AGREES_with_the_fences_own_sql (packages.spine.tests.test_console_posture.SendPostureTest.test_the_display_AGREES_with_the_fences_own_sql) ... ok

----------------------------------------------------------------------
Ran 42 tests in 31.832s

OK

```

## Complete independent output: map

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration

```

## Complete independent output: all-five

```text
check_landing: base ac26388c7d81  head HEAD  5 commit(s)  7 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✗ REFUSED 5 commit(s), parsed by `git interpret-trailers --parse`
  ✗ e956e6b:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, codex-session
  ✗ 69480ed:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, codex-session
  ✗ 627f6cf:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, codex-session
  ✗ 7571a5a:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, codex-session
  ✗ 6bc50cd:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, codex-session
  A TRAILER IS A KEY IN THE COMMIT MESSAGE'S LAST PARAGRAPH.
  A blank line above a key puts it OUTSIDE the trailer block and
  git does not parse it. Keep the declaration, the session and
  the attribution CONTIGUOUS, with no blank line between them.
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 1540 added line(s) in 7 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✗ REFUSED — check(s) 3

```

## Independent startup-straddle output

```json
{
  "expected_since": "2026-01-01T00:08:20+00:00",
  "grace": 10,
  "decision": {
    "condition": "no_first_completion_observed",
    "progress": false,
    "recover": false,
    "reason": "no_first_completion_observed",
    "clock_consistent": true,
    "unchanged_seconds": 400.99,
    "source_age_seconds": null,
    "startup_timing": "source_clock_anchor",
    "rebaseline": false
  },
  "timing": {
    "previous": {
      "outcome": "read",
      "observed_tenant_id": "00000000-0000-4000-8000-000000000001",
      "mark": null,
      "db_time": "2026-01-01T00:08:21+00:00",
      "mono_start": 401,
      "mono_end": 401.01,
      "wall_started_at": "2026-01-01T00:08:21+00:00"
    },
    "null_observed_seconds": 400.99,
    "ever_recorded": false,
    "unchanged_since": 0.01
  },
  "source_seconds_after_expectation": 1
}
```
