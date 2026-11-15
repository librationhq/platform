*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 2 times; the original's sha256 is `dbe432722b4a0e62`, as this directory's README records.*

*Saved verbatim from the report of maker 8298 on RA-1; nothing below this line is added or removed.*

#8298 MAKER RA-1 round 4: re-key to 0139 on main dde7590ce

Worker 8298, the same maker, root 6319's round 4 (started `2026-11-14T11:33:46Z`, W/8298/STARTED-r4; clock 180 minutes). W = `<HOME>/Work/libration-campaign/codex-reviews-2026-10-16`; F = `<HOME>/Work/libration-worktrees/ra-1-cure-8298`; C = F/clone; S = F/s; E = W/8298/evidence. Earlier reports: W/8298/FINAL.md, W/8298/FINAL-r2.md. Every time is from the system clock. No `ponytail:` comment was written.

## For root

1. **Head** `claude/ra-1-cure-8298` in C at `5cf08f14851bafb2b5abe166a411f2df39ba8a87`, two commits over `f4be3ded9`: c6 `00a44b645` `fix: the living-audience migration takes number 0139`; c7 `5cf08f148` `chore: the living-audience manifest's records updated`. Nothing amended; nothing pushed.
2. **The number:** `db/migrations/0139_the_living_audience_is_compared.sql` (main `dde7590ce` ends at `0138_the_role_zone_name_uses_the_shared_law.sql`; measured with `git ls-tree` at main). Route: a rename on the branch with every reference moved (the engine's `migration-rekey` row keeps the file's bytes, and this file records its own version, which `test_each_migration_records_itself` reads; the engine at dde7590ce is unchanged in `checks.py`, `merge.py`, `merged.py` since 96f87e85c).
3. **Search** (`scripts/numsearch_8298.py`, the unit's 11 paths): before, `0137` 9 hits (the file name, its lines 1, 4, 63, people.py:1003, draft.py:283, living_audience.py:23, worker.py:2042, the map's line 1379) and `0139` 0; after, `0137` 0 and `0139` the same 9 places. Proof: `RESULT files changed 6 bad 0` on both interpreters.
4. **Both sides** over the merge base `c6663adb0` (two NUL-separated name lists): `['ARCHITECTURE_MAP.md']` alone, carried by its `regenerate-map` row; F-3 adds no other path the unit changes.
5. **F-3 and RA-1 share nothing** in behaviour: no table, column, function, trigger or code path in common, and their order does not matter (section below, with lines).
6. **Runs:** on main dde7590ce merged with the head (TMHH), each module on 3.12.14 and 3.14.3, all as expected: the new witness unsabotaged `OK` (`Ran 1 test in 47.172s`, `Ran 1 test in 35.658s`); under b6 and b6b `FAILED (failures=1)` on both, each `FAIL [leg='axis'] :775: BEHAVIOR: a park task stands from a faulted record`; `test_living_audience_cure` `Ran 13 tests` OK; `test_living_audience` `Ran 7 tests` OK; `test_migrations` `Ran 10 tests` OK; `test_migration_release` `Ran 20 tests` OK; `test_db_template` `Ran 17 tests` OK; `test_archmap` `Ran 13 tests` OK; `test_tenancy_guard` `Ran 11 tests` OK; `test_bootstrap_ri` `Ran 18 tests` OK; `test_journey_4_maintainer_recovers` `Ran 1 test` OK; `test_suite_integrity` `Ran 6 tests` OK; `test_operator_roles` (F-3's) `Ran 9 tests` OK; the eleven manifest-reading tests of `test_landing_engine` `Ran 11 tests` OK. Every line in the table below.
7. **Dry** (local date 2026-11-14, main dde7590ce, its own engine, over a DRAFT of this report's save): (i) `CHECK: every pre-merge refusal passed for RA-1 on main at dde7590ce; register entry 65 is next; nothing written` and `PACKAGE cbbb69c0192d00c9`; (ii) on a stand-in main with one fictional register commit `CHECK: every pre-merge refusal passed for RA-1 on main at 5a594dacd; register entry 66 is next; nothing written` and `PACKAGE 8da2e4a324ce36ee`. Landing message 15,465 bytes in each; banner 72 lines + 1 blank, longest 78; every copied ending stands (4 in the banner, 7 in the message); one wrapped banner line opens with a spelled count word, the engine's fixed clause (`> one test made of its last line. …`, line 52), as in my earlier rounds.
8. **Record:** `final_maker` = `M-RA-1-cure-r4-8298-report.md` (`at-dry`); my round-two report `M-RA-1-cure-r3-8298-report.md` placed `lane` by the test (sha256 `17a49af1f3e150de33d1089dbf24f93d8580dd03d98e1c54d6c6cc9b1b202e24`); every other row as before: `lane` 8, `not_carried` 18. No row for door 8304.
9. **Saves root copies:** W/8298/saves/, 27 after this round: the 26 of earlier rounds (unchanged bytes) and this report's, made after its last byte.
10. **Scans** over `f4be3ded9..5cf08f148`: `walled paths: 0`; `hits by class: {'person-data:email': 2}`, each the co-author trailer; `wall paths: 0 of 8 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 20 new object(s) of f4be3ded9..5cf08f148`. Screen over the range and each message: `FAILING HITS: 0`.
11. **Not finished:** nothing of the brief's six items. CI's Linux run is CI's; the dry reads a draft of this report's save (W/8298/COMPLETION-r4.json holds the dry over the real save). Gate wait: BANNER-COPIES-ENDINGS's marker from 12:04:56Z to 12:10:08Z (about 312 s); my driver stopped the row in flight (`test_db_template-H-312`, kept as `runs/test_db_template-H-312.void-1794657911`) and ran it again after the marker went (`Ran 17 tests in 308.477s` OK). Its pull request 406 then closed unmerged; main stayed dde7590ce.

## Main

```
2026-11-14T11:33:46Z (STARTED-r4), Sat Nov 14 17:03:46 IST 2026
GATE-ACTIVE: absent
f4be3ded9f84a75c9721d1ff3978fd022dbdfbd3	refs/heads/claude/ra-1-cure-8298
dde7590ce2a2b5176a74f72c4568e4b1511210bd	refs/heads/main
[]   (gh pr list --state open)
```

`git log a6c4fe3b1..dde7590ce`: one landing, `dde7590 land: the fictional campus names its active role holders — F-3 (rulings 64 89 123 235 286) (#405)`, 19 paths (E: `git diff --name-status a6c4fe3b1 dde7590ce`): the map, `db/apply_harness.py`, a fixtures registry, migrations 0137 and 0138, `packages/spine/roles.py`, `test_access_matrix`, `test_migrations`, `test_operator_roles` (new), `test_tenant_coherence`, register, plan, log, evidence and its manifest. Of these only the map is a unit path.

## c6, the re-key

`rekey.py` (maker 7409's, my copy unchanged): `DRY re-key 0137 -> 0139: 7 tokens in 5 files; rename db/migrations/0137_the_living_audience_is_compared.sql -> db/migrations/0139_the_living_audience_is_compared.sql`, then written; the map regenerated by `tools/archmap.py`. Proof (E/rekey-proof-r4.txt):

```
M ARCHITECTURE_MAP.md -> ARCHITECTURE_MAP.md: equal to HEAD with 0137->0139 only: True; tokens moved 1
R095 db/migrations/0137_the_living_audience_is_compared.sql -> db/migrations/0139_the_living_audience_is_compared.sql: equal to HEAD with 0137->0139 only: True; tokens moved 3
M packages/spine/criteria/people.py -> packages/spine/criteria/people.py: equal to HEAD with 0137->0139 only: True; tokens moved 1; ast without docstrings equal: True
M packages/spine/notify/draft.py -> packages/spine/notify/draft.py: equal to HEAD with 0137->0139 only: True; tokens moved 1; ast without docstrings equal: True
M packages/spine/notify/living_audience.py -> packages/spine/notify/living_audience.py: equal to HEAD with 0137->0139 only: True; tokens moved 1; ast without docstrings equal: True
M packages/spine/worker.py -> packages/spine/worker.py: equal to HEAD with 0137->0139 only: True; tokens moved 1; ast without docstrings equal: True
RESULT files changed 6 bad 0
rc=0
RESULT files changed 6 bad 0
```

Search (E/numsearch-r4.txt):

```
-- before (f4be3ded9)
f4be3ded9 number 0137: 9 hit(s) in 11 unit path(s): ['ARCHITECTURE_MAP.md:1379', 'db/migrations/0137_the_living_audience_is_compared.sql (the file name)', 'db/migrations/0137_the_living_audience_is_compared.sql:1', 'db/migrations/0137_the_living_audience_is_compared.sql:4', 'db/migrations/0137_the_living_audience_is_compared.sql:63', 'packages/spine/criteria/people.py:1003', 'packages/spine/notify/draft.py:283', 'packages/spine/notify/living_audience.py:23', 'packages/spine/worker.py:2042']
f4be3ded9 number 0139: 0 hit(s) in 11 unit path(s): []
-- after c6 (00a44b645)
HEAD number 0137: 0 hit(s) in 11 unit path(s): []
HEAD number 0139: 9 hit(s) in 11 unit path(s): ['ARCHITECTURE_MAP.md:1379', 'db/migrations/0139_the_living_audience_is_compared.sql (the file name)', 'db/migrations/0139_the_living_audience_is_compared.sql:1', 'db/migrations/0139_the_living_audience_is_compared.sql:4', 'db/migrations/0139_the_living_audience_is_compared.sql:63', 'packages/spine/criteria/people.py:1003', 'packages/spine/notify/draft.py:283', 'packages/spine/notify/living_audience.py:23', 'packages/spine/worker.py:2042']
```

The manifest, the register and the catalogue: the manifest names no migration number or file; the unit adds no register entry or catalogue row on its branch (the engine writes the register entry at landing). Saves and their placing read no migration number. History and saved reports are not rewritten. On the merged tree TMHH (below) main's own `0137_the_campus_seats_its_roles.sql` and `0138_the_role_zone_name_uses_the_shared_law.sql` keep their blobs (`66f236a371f1`, `be03c75685a9` at main and at TMHH); `capture()`: `capture OK 139 migrations, last 0139`; `archmap --check` exit 0 on both interpreters at TMHH.

## F-3 against RA-1

- **RA-1's migration** (`0139_…`, at the head): `:31` `ALTER TABLE spine.impact_snapshots ADD COLUMN seeds text[];`, `:37` `ALTER TABLE spine.notices ADD COLUMN living_delta_digest bytea;`, `:50` `ALTER TABLE spine.notices ADD COLUMN living_delta_parked boolean;`, their comments and its self-record (`:63`). No table, trigger, policy, function or row.
- **F-3's 0137** (`0137_the_campus_seats_its_roles.sql` at main): `:79` `CREATE TABLE spine.operator_roles (`, its index `:102`, row-level security `:106-109`, the function `spine.operator_roles_shield_enclosure()` `:111` and its ALWAYS trigger `:127-130`, an INSERT into `spine.operators` `:138` and into `spine.operator_roles` `:147`, its self-record `:166`. **F-3's 0138**: `:9-11` drops and re-adds the CHECK `operator_roles_zone_is_a_name` on `spine.operator_roles`; self-record `:15`.
- **By search** (grep over main's and the head's blobs, counts only): F-3's two migrations, `roles.py` and the fixtures registry name none of `impact_snapshots`, `notices`, `living_delta`, `escalation_tasks`, `stale_pending`, `event_staging`, `living_audience`, `open_task` (0 hits but the English verb "seeds" in three comment lines); F-3's `db/apply_harness.py` diff names none of them (0 lines); none of the unit's 11 paths names `operator_roles`, `roles.py`, `shield_enclosure` or `role_zone` (0 each).
- **Order:** RA-1 adds columns to two tables F-3 does not touch, and no trigger or RLS table, so the corpus anchors main's `test_migrations` asserts (116 ALWAYS, 69 RLS after F-3) are unchanged by a 139th file; main's number-keyed weakening list (`"0138": ["DROP CONSTRAINT"]`) needs no entry for an ADD COLUMN. The engine's dry recomputes the anchors over the merged corpus and passes (below).
- **Conclusion:** no change in substance to RA-1's migration; no stop.

## Runs, on main dde7590ce merged with the head

TMHH `6e7e7e318` (map regenerated); one module per process, `SPINE_TEST_WORKER=8298`, the Docker probe and the unittest count at each start; the witness rows in a scratch worktree SBH of TMHH, each spec restored blob-equal. `scripts/table_8298.py queue-q7.tsv`:

| row | tree | python | target | specs | start -> end (UTC) | probe s start -> end | unittest procs start/end | exit | Ran | last line | red at (frames: message) | restore | pair |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w-ctl-H-312 | SBH 6e7e7e318 | 3.12.14 | cure.IHS.<new witness> | - | 11:36:27Z -> 11:37:17Z | 0.080299 -> 0.103112 | 3/3 | 0 | `Ran 1 test in 47.172s` | `OK` | - | - | - |
| w-b6-H-312 | SBH 6e7e7e318 | 3.12.14 | cure.IHS.<new witness> | b6_axis_after_commit | 11:37:18Z -> 11:38:04Z | 0.087248 -> 0.069586 | 3/3 | 1 | `Ran 1 test in 41.064s` | `FAILED (failures=1)` | FAIL [leg='axis'] :775: BEHAVIOR: a park task stands from a faulted record | restored packages/spine/notify/living_audience.py worktree blob f8f177964685 tree HEAD blob f8f177964685 equal True; tracked porcelain lines 0 | - |
| w-b6b-H-312 | SBH 6e7e7e318 | 3.12.14 | cure.IHS.<new witness> | b6b_axis_after_commit_hooked | 11:38:06Z -> 11:38:51Z | 0.072441 -> 0.040557 | 3/3 | 1 | `Ran 1 test in 39.439s` | `FAILED (failures=1)` | FAIL [leg='axis'] :775: BEHAVIOR: a park task stands from a faulted record | restored packages/spine/notify/living_audience.py worktree blob f8f177964685 tree HEAD blob f8f177964685 equal True; tracked porcelain lines 0 | - |
| w-ctl-H-314 | SBH 6e7e7e318 | 3.14.3 | cure.IHS.<new witness> | - | 11:38:52Z -> 11:39:33Z | 0.083314 -> 0.080229 | 3/3 | 0 | `Ran 1 test in 35.658s` | `OK` | - | - | - |
| w-b6-H-314 | SBH 6e7e7e318 | 3.14.3 | cure.IHS.<new witness> | b6_axis_after_commit | 11:39:34Z -> 11:40:14Z | 0.068682 -> 0.037601 | 3/3 | 1 | `Ran 1 test in 33.567s` | `FAILED (failures=1)` | FAIL [leg='axis'] :775: BEHAVIOR: a park task stands from a faulted record | restored packages/spine/notify/living_audience.py worktree blob f8f177964685 tree HEAD blob f8f177964685 equal True; tracked porcelain lines 0 | - |
| w-b6b-H-314 | SBH 6e7e7e318 | 3.14.3 | cure.IHS.<new witness> | b6b_axis_after_commit_hooked | 11:40:15Z -> 11:40:55Z | 0.054733 -> 0.027859 | 3/3 | 1 | `Ran 1 test in 33.509s` | `FAILED (failures=1)` | FAIL [leg='axis'] :775: BEHAVIOR: a park task stands from a faulted record | restored packages/spine/notify/living_audience.py worktree blob f8f177964685 tree HEAD blob f8f177964685 equal True; tracked porcelain lines 0 | - |
| test_living_audience_cure-H-312 | TMHH 6e7e7e318 | 3.12.14 | cure | - | 11:40:56Z -> 11:41:56Z | 0.036885 -> 0.204775 | 3/3 | 0 | `Ran 13 tests in 55.835s` | `OK` | - | - | - |
| test_living_audience_cure-H-314 | TMHH 6e7e7e318 | 3.14.3 | cure | - | 11:41:58Z -> 11:43:03Z | 0.06994 -> 0.068468 | 3/3 | 0 | `Ran 13 tests in 59.180s` | `OK` | - | - | - |
| test_living_audience-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_living_audience | - | 11:43:04Z -> 11:43:54Z | 0.069975 -> 0.107256 | 3/3 | 0 | `Ran 7 tests in 46.774s` | `OK` | - | - | - |
| test_living_audience-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_living_audience | - | 11:43:56Z -> 11:44:46Z | 0.097809 -> 0.059577 | 3/3 | 0 | `Ran 7 tests in 43.682s` | `OK` | - | - | - |
| test_migrations-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_migrations | - | 11:44:47Z -> 11:44:53Z | 0.075905 -> 0.051515 | 3/3 | 0 | `Ran 10 tests in 1.470s` | `OK` | - | - | - |
| test_migrations-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_migrations | - | 11:44:54Z -> 11:44:59Z | 0.073397 -> 0.109888 | 3/3 | 0 | `Ran 10 tests in 1.204s` | `OK` | - | - | - |
| test_migration_release-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_migration_release | - | 11:45:00Z -> 11:47:21Z | 0.105511 -> 0.116238 | 3/3 | 0 | `Ran 20 tests in 138.022s` | `OK` | - | - | - |
| test_migration_release-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_migration_release | - | 11:47:22Z -> 11:49:38Z | 0.105663 -> 0.321354 | 3/3 | 0 | `Ran 20 tests in 134.476s` | `OK` | - | - | - |
| test_archmap-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_archmap | - | 11:49:41Z -> 11:50:22Z | 0.582557 -> 0.52066 | 3/3 | 0 | `Ran 13 tests in 35.873s` | `OK` | - | - | - |
| test_archmap-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_archmap | - | 11:50:26Z -> 11:50:51Z | 0.422646 -> 0.088764 | 3/3 | 0 | `Ran 13 tests in 22.401s` | `OK` | - | - | - |
| test_tenancy_guard-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_tenancy_guard | - | 11:50:53Z -> 11:51:44Z | 0.188 -> 0.180299 | 3/3 | 0 | `Ran 11 tests in 46.484s` | `OK` | - | - | - |
| test_tenancy_guard-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_tenancy_guard | - | 11:51:45Z -> 11:52:31Z | 0.084441 -> 0.380301 | 3/2 | 0 | `Ran 11 tests in 42.745s` | `OK` | - | - | - |
| test_bootstrap_ri-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_bootstrap_ri | - | 11:52:33Z -> 11:52:59Z | 0.108948 -> 0.09429 | 2/2 | 0 | `Ran 18 tests in 21.703s` | `OK` | - | - | - |
| test_bootstrap_ri-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_bootstrap_ri | - | 11:53:00Z -> 11:53:25Z | 0.08585 -> 0.106831 | 2/2 | 0 | `Ran 18 tests in 22.597s` | `OK` | - | - | - |
| test_journey_4_maintainer_recovers-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_journey_4_maintainer_recovers | - | 11:53:27Z -> 11:54:27Z | 0.123416 -> 0.060888 | 2/2 | 0 | `Ran 1 test in 55.094s` | `OK` | - | - | - |
| test_journey_4_maintainer_recovers-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_journey_4_maintainer_recovers | - | 11:54:28Z -> 11:55:24Z | 0.094987 -> 0.061947 | 2/2 | 0 | `Ran 1 test in 52.177s` | `OK` | - | - | - |
| test_suite_integrity-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_suite_integrity | - | 11:55:25Z -> 11:58:10Z | 0.102877 -> 0.07828 | 2/2 | 0 | `Ran 6 tests in 161.301s` | `OK` | - | - | - |
| test_suite_integrity-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_suite_integrity | - | 11:58:11Z -> 12:00:47Z | 0.078062 -> 0.04628 | 2/2 | 0 | `Ran 6 tests in 153.219s` | `OK` | - | - | - |
| test_operator_roles-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_operator_roles | - | 12:00:48Z -> 12:01:28Z | 0.081853 -> 0.049876 | 2/2 | 0 | `Ran 9 tests in 36.048s` | `OK` | - | - | - |
| test_operator_roles-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_operator_roles | - | 12:01:29Z -> 12:02:04Z | 0.066097 -> 0.043723 | 2/0 | 0 | `Ran 9 tests in 31.923s` | `OK` | - | - | - |
| test_db_template-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_db_template | - | 12:10:11Z -> 12:15:22Z | 0.032069 -> 0.03767 | 0/0 | 0 | `Ran 17 tests in 308.477s` | `OK` | - | - | - |
| test_db_template-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_db_template | - | 12:15:22Z -> 12:20:28Z | 0.031586 -> 0.026307 | 0/0 | 0 | `Ran 17 tests in 304.680s` | `OK` | - | - | - |
| le11-H-312 | TMHH 6e7e7e318 | 3.12.14 | test_landing_engine.LandingEngine.test_the_supplied_unit_reversal_scopes_keep_functional_dependencies_and_preserve_proof,test_landing_engine.LandingEngine.test_the_reversal_names_only_the_change_classes_the_unit_has,test_landing_engine.LandingEngine.test_the_engines_own_manifest_loads_and_enters_its_register_entry,test_landing_engine.LandingEngine.test_every_network_read_the_engine_makes_is_named_in_its_manifest,test_landing_engine.LandingEngine.test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated,test_landing_engine.LandingEngine.test_a_bespoke_resolution_whose_hunks_moved_refuses,test_landing_engine.LandingEngine.test_a_self_tip_unit_lands_by_its_own_route_its_signing_door_named_only_before_run,test_landing_engine.LandingEngine.test_a_manifest_copy_that_differs_from_the_tips_committed_one_refuses_at_check_dry_and_run,test_landing_engine.LandingEngine.test_a_typed_tip_manifest_is_bound_to_mains_committed_copy_and_its_bespoke_pins,test_landing_engine.LandingEngine.test_a_title_holding_a_control_character_refuses_at_load,test_landing_engine.JointRecordsPart.test_a_manifest_or_report_off_its_landed_digest_or_pin_or_unlanded_refuses | - | 12:20:28Z -> 12:21:03Z | 0.038549 -> 0.041896 | 0/0 | 0 | `Ran 11 tests in 32.584s` | `OK` | - | - | - |
| le11-H-314 | TMHH 6e7e7e318 | 3.14.3 | test_landing_engine.LandingEngine.test_the_supplied_unit_reversal_scopes_keep_functional_dependencies_and_preserve_proof,test_landing_engine.LandingEngine.test_the_reversal_names_only_the_change_classes_the_unit_has,test_landing_engine.LandingEngine.test_the_engines_own_manifest_loads_and_enters_its_register_entry,test_landing_engine.LandingEngine.test_every_network_read_the_engine_makes_is_named_in_its_manifest,test_landing_engine.LandingEngine.test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated,test_landing_engine.LandingEngine.test_a_bespoke_resolution_whose_hunks_moved_refuses,test_landing_engine.LandingEngine.test_a_self_tip_unit_lands_by_its_own_route_its_signing_door_named_only_before_run,test_landing_engine.LandingEngine.test_a_manifest_copy_that_differs_from_the_tips_committed_one_refuses_at_check_dry_and_run,test_landing_engine.LandingEngine.test_a_typed_tip_manifest_is_bound_to_mains_committed_copy_and_its_bespoke_pins,test_landing_engine.LandingEngine.test_a_title_holding_a_control_character_refuses_at_load,test_landing_engine.JointRecordsPart.test_a_manifest_or_report_off_its_landed_digest_or_pin_or_unlanded_refuses | - | 12:21:04Z -> 12:21:39Z | 0.030345 -> 0.045998 | 0/0 | 0 | `Ran 11 tests in 32.288s` | `OK` | - | - | - |

Modules F-3 changed: RA-1 touches none of them; `test_operator_roles` (new in F-3) ran above over the corpus with 0139 in it. `test_access_matrix` and `test_tenant_coherence` were not run: they read no migration file by name or glob, and RA-1 changes nothing they import; CI's.

## The record (c7)

`final_maker` moved to this report, `M-RA-1-cure-r4-8298-report.md` (`sha256 = "at-dry"`). My round-two report, `M-RA-1-cure-r3-8298-report.md` (the earlier final maker), placed by the lane test (my copy of W/8290/scripts/lane.py, as before; main's `carry.py` and `pii.py` unchanged since 96f87e85c): `read as maker 8298 3 | last COMPLETE | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane` (E/lane-r4.txt); its row carries its sha256. Every other row as my earlier rounds placed it. Main's `manifest.load`: `load ok lane 8 not_carried 18`.

## The dry

Main measured just before: `dde7590ce2a2b5176a74f72c4568e4b1511210bd`, no pull request open (406 had closed unmerged), no gate marker. Stand-ins as in my earlier rounds (`scripts/drystand_8298.py`): (i) main as it stands, (ii) main plus one single-parent `land:` commit appending a fictional register entry; main's engine by `git archive dde7590ce tools/landing`; the hand a byte copy of REC plus my 26 saves and a DRAFT of this report's save. Local date `Sat Nov 14 17:55:59 IST 2026` before and `Sat Nov 14 17:56:15 IST 2026` after. The stand-in folder's absolute path is written `F` below; nothing else is changed.

```
drystand d5 2026-11-14T12:25:59Z main dde7590ce2a2b5176a74f72c4568e4b1511210bd tip 5cf08f14851bafb2b5abe166a411f2df39ba8a87 local date 2026-11-14
engine main: tools/landing at dde7590ce
stand-in i: main dde7590ce2a2b5176a74f72c4568e4b1511210bd
stand-in ii: main 5a594dacda341befe8e3a3c9b788ba51911676b8
stand-in i engine main check: exit 0 | CHECK: every pre-merge refusal passed for RA-1 on main at dde7590ce; register entry 65 is next; nothing written
stand-in i engine main dry: exit 0 | DRY RUN — nothing written in <clone>. Would insert 72 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1951. The code PR: its diff, measured as the CI door measures it, is 175,492 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 8 reports in 2 part(s). | PACKAGE cbbb69c0192d00c9 — the texts are in F/s/d5/out-i-main; the signing door's report must quote this line.
  clone i porcelain after: 0
stand-in ii engine main check: exit 0 | CHECK: every pre-merge refusal passed for RA-1 on main at 5a594dacd; register entry 66 is next; nothing written
stand-in ii engine main dry: exit 0 | DRY RUN — nothing written in <clone>. Would insert 72 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1951. The code PR: its diff, measured as the CI door measures it, is 175,492 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 8 reports in 2 part(s). | PACKAGE 8da2e4a324ce36ee — the texts are in F/s/d5/out-ii-main; the signing door's report must quote this line.
  clone ii porcelain after: 0
END 2026-11-14T12:26:15Z worst 0
```

The copied endings (`scripts/endings_8298.py`; each banner line's `> ` taken off, lines joined by one space; each ending against its report's own last line; E/dries-read-r4.txt):

```
== i land-msg bytes 15465
banner-wrapped.txt | DOOR-RA-1-precheck-6460.md | given REFUSED | stands True
banner-wrapped.txt | DOOR-RA-1-ordinary-r2-6482.md | given REFUSED (held, not quoted) | stands True
banner-wrapped.txt | DOOR-RA-1-bypass-r5-7406.md | given REFUSED (held, not quoted) | stands True
banner-wrapped.txt | DOOR-RA-1-bypass-r6-8288.md | given REFUSED (held, not quoted) | stands True
banner-wrapped.txt | endings read 4 |  | 
land-msg.txt | DOOR-RA-1-ordinary-r2-6482.md | given REFUSED (held, not quoted) | stands True
land-msg.txt | DOOR-RA-1-bypass-r5-7406.md | given REFUSED (held, not quoted) | stands True
land-msg.txt | DOOR-RA-1-bypass-r6-8288.md | given REFUSED (held, not quoted) | stands True
land-msg.txt | DOOR-RA-1-precheck-6460.md | given REFUSED | stands True
land-msg.txt | DOOR-RA-1-ordinary-r3-6495.md | given SAFE | stands True
land-msg.txt | DOOR-RA-1-ordinary-r4-7010.md | given SAFE | stands True
land-msg.txt | DOOR-RA-1-bypass-r4-7011.md | given SAFE | stands True
land-msg.txt | endings read 7 |  | 
wrapped banner lines opening with a count word: 1 [(52, '> one test made of its last line. Door 6460, its first read,')]
== ii land-msg bytes 15465
banner-wrapped.txt | DOOR-RA-1-precheck-6460.md | given REFUSED | stands True
banner-wrapped.txt | DOOR-RA-1-ordinary-r2-6482.md | given REFUSED (held, not quoted) | stands True
banner-wrapped.txt | DOOR-RA-1-bypass-r5-7406.md | given REFUSED (held, not quoted) | stands True
banner-wrapped.txt | DOOR-RA-1-bypass-r6-8288.md | given REFUSED (held, not quoted) | stands True
banner-wrapped.txt | endings read 4 |  | 
land-msg.txt | DOOR-RA-1-ordinary-r2-6482.md | given REFUSED (held, not quoted) | stands True
land-msg.txt | DOOR-RA-1-bypass-r5-7406.md | given REFUSED (held, not quoted) | stands True
land-msg.txt | DOOR-RA-1-bypass-r6-8288.md | given REFUSED (held, not quoted) | stands True
land-msg.txt | DOOR-RA-1-precheck-6460.md | given REFUSED | stands True
land-msg.txt | DOOR-RA-1-ordinary-r3-6495.md | given SAFE | stands True
land-msg.txt | DOOR-RA-1-ordinary-r4-7010.md | given SAFE | stands True
land-msg.txt | DOOR-RA-1-bypass-r4-7011.md | given SAFE | stands True
land-msg.txt | endings read 7 |  | 
wrapped banner lines opening with a count word: 1 [(52, '> one test made of its last line. Door 6460, its first read,')]
```

A probe dry at 11:38Z on the same main over an earlier draft also passed `check` (`register entry 65 is next`); superseded.

## The scans and the screen

```
## push_scan
push set f4be3ded9..5cf08f148: 20 objects {'commit': 2, 'tree': 11, 'blob': 7}; commits 2
walled paths: 0
hits by class: {'person-data:email': 2}
  person-data:email: 2 at ['message 5cf08f148', 'message 00a44b645']
exit 0
## wall_paths
wall paths: 0 of 8 changed paths; control-character paths: 0
exit 0
## person_terms
person terms: NEW 0, INHERITED 0, over 20 new object(s) of f4be3ded9..5cf08f148
exit 0
00a44b645 1 address line(s); all the trailer: True
5cf08f148 1 address line(s); all the trailer: True
range rc=0 FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 2
c6 rc=0 FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0
c7 rc=0 FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0
```

## Slips

None found this round.

COMPLETE
