*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4622 — the deletion batch's restores after bypass door 4571 (B1, A5)

*Maker 4622 (Opus 5.5). Brief: `…/546409d0-…/scratchpad/briefs/batch-restore-MAKER-4622.md`. I made three commits, one on each share branch the brief names, each in its own worktree, and pushed each branch fast-forward. I did not land, merge, open a pull request, touch main, amend or force-push. I spawned no agents. No product byte is in any commit: every σ was applied by a driver, measured and reverted, with the target's blob asserted equal to HEAD's and the porcelain snapshot asserted unchanged. Scratch (volatile): `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4622/`. It holds the drivers, every σ diff (`sigma/`) and one `runs/<label>.{json,log}` per run (54 records).*

## 0 · The result in one paragraph

- **B1's nine are restored**, byte-equal to `96a6c051`. Each is red alone on my bytes under the door's own σ (O1–O9) and green without it.
  - notify: #2, #4, #13, #15;
  - console: five `ConsoleReadPathTest` tests.
- **A5's fourteen rows were all probed.** Each got at least one σ of its assertion class, and none was restored unprobed.
  - **Three are restored:**
    - notify #1 (`test_ROUTINE_by_day…`), with its module constant `DAY`;
    - engine row 7 (`…BY_PATH_LOAD…`);
    - engine row 8 (`…REFERENCES_class_set…`), with its helper `_reference_sites`.
  - **Eleven stay deleted or folded:**
    - notify #29;
    - console P22, P24, P50, P58, V044 and #45;
    - engine rows 5, 6, 9 and 12.
- **Totals: 12 tests restored** (9 + 3).
- **After my commits** the four shares remove **56** tests, down from 68:
  - front 7 (untouched by me);
  - engine 20;
  - notify 7;
  - console 22.
- They restore **54** byte-equal: 31 + 9 + 9 + 5.

## 1 · The tips and the commits

| branch | built on (tip at start) | my commit (pushed) | numstat (file · +/−) |
|---|---|---|---|
| `claude/batch-notify-4573` | `c2ed568cb7d92122e8c2731bd77a4eaf073b63b5` | **`c02f1bad656e7ad3d616627c1e1ae0ad8fa33396`** | `test_cascade.py` 43/0 · `test_cascade_cancel.py` 71/5 · `test_full_loop_rehearsal.py` 4/2 · `test_living_loop.py` 18/4 |
| `claude/batch-console-4556` | `e163e359f45d0aa27484d92a0f822b8fed6c3bb4` | **`a462969e8fa8b3a81fe1f65516a79698b22f9f46`** | `test_console.py` 220/0 |
| `claude/batch-engine-4574` | `b7bc2e7f712cbf570b057e6a29ceea8caca9a788` | **`c5d3222f64fb6cd54d12f27377b144c956174f0f`** | `test_tranche_stop_law.py` 64/0 |

- **The start tips were verified before any command chain.** `git rev-parse` of each local branch and its `origin/` gave the same sha: `c2ed568c…`, `e163e359…` and `b7bc2e7f…`. All three sit on `96a6c05129f70a03cc4f224ec58ea096cd113305`.

**The files after the commits** (`wc -l`, then sha256 to 16 hex, read at the pushed heads):

| file | lines | sha256 |
|---|---:|---|
| `packages/spine/tests/test_cascade.py` | 233 | `ff583b72632382c7` |
| `packages/spine/tests/test_cascade_cancel.py` | 944 | `9b4974cdad95e835` |
| `packages/spine/tests/test_full_loop_rehearsal.py` (notify branch) | 1059 | `dd2716f2301c5fa1` |
| `packages/spine/tests/test_living_loop.py` (notify branch) | 2890 | `dada99ba542b10cf` |
| `packages/spine/tests/test_console.py` | 2331 | `5e82354fd5d55dc8` |
| `packages/spine/tests/test_tranche_stop_law.py` | 843 | `ad6668db0ebdd278` |

- **Worktrees**, each detached at its branch's tip, because each branch is checked out in its maker's worktree:
  - `~/Work/.libration-platform-worktrees/batch-notify-4622`
  - `…/batch-console-4622`
  - `…/batch-engine-4622`
- **Pushes.** Each push was `git push origin HEAD:refs/heads/<branch>`, a fast-forward. Result lines:
  - `c2ed568c..c02f1bad  HEAD -> claude/batch-notify-4573`
  - `e163e359..a462969e  HEAD -> claude/batch-console-4556`
  - `b7bc2e7f..c5d3222f  HEAD -> claude/batch-engine-4574`
  - After each push, `git ls-remote` printed the pushed sha.
- **State at the end.** `git status --porcelain` printed 0 lines in all three worktrees.
- **Revert commands** (each returns its branch to the start tip; no product file moves):
  - `git revert c02f1bad656e7ad3d616627c1e1ae0ad8fa33396`
  - `git revert a462969e8fa8b3a81fe1f65516a79698b22f9f46`
  - `git revert c5d3222f64fb6cd54d12f27377b144c956174f0f`
- **Trailers.** Each commit ends with the three contiguous trailers the brief gives. `check_landing` parsed every one (§5).

## 2 · The restorations, and the ast proof

- **Tools.**
  - `restore.py`: maker 4591's copy, with only its worktree re-pointed (now `argv[1]`). It restores the named methods from `96a6c051` in their original places, from the deletion blocks.
  - `fnsha.py`: maker 4591's ast proof, with its worktree and list re-pointed.
- **Hand fixes.**
  - One blank line before the restored `test_UNCLASSIFIED…` was missing, so I inserted it by hand. The function's own bytes are unaffected, and the proof below shows it.
  - `DAY` (`# 2026-08-07 21:00Z == 14:00 in Los Angeles.` / `DAY = datetime(2026, 8, 7, 21, 0, tzinfo=timezone.utc)`) went back beside `NIGHT` by hand. It is a module constant, and #1 alone used it.
- **Whole files now equal to `96a6c051`.**
  - `test_tranche_stop_law.py` is byte-equal (`diff` rc 0).
  - `test_console.py` differs from base only by the sixth `ConsoleReadPathTest` (`test_the_queue_is_NOT_EMPTY…`), which stays deleted.
  - `test_cascade.py` differs only by `test_an_URGENT_notice_is_NEVER_blocked_by_the_missing_timezone`, which stays folded.

**Pasted, notify.** Run as `fnsha.py <notify wt> WT restored_notify5.json` on the final working bytes:
```
test_cascade.py::Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback  96a6c051 L98-115 8a3fe9c34063399d  WT L98-115 8a3fe9c34063399d  equal=True
test_cascade.py::Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED  96a6c051 L141-153 5da20b6d002132ea  WT L131-143 5da20b6d002132ea  equal=True
test_cascade.py::Cascade.test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held  96a6c051 L224-230 9598dec589475676  WT L214-220 9598dec589475676  equal=True
test_cascade_cancel.py::CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN  96a6c051 L459-485 84f96d9ac817694d  WT L443-469 84f96d9ac817694d  equal=True
test_cascade_cancel.py::CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL  96a6c051 L487-517 be7873ada36b34b0  WT L471-501 be7873ada36b34b0  equal=True
ALL EQUAL 5
rc=0
```

**Pasted, console:**
```
test_console.py::ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue  96a6c051 L1176-1218 b9cc8d2e4160e2a7  WT L1176-1218 b9cc8d2e4160e2a7  equal=True
test_console.py::ConsoleReadPathTest.test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update  96a6c051 L678-739 89c689e4d60c9747  WT L678-739 89c689e4d60c9747  equal=True
test_console.py::ConsoleReadPathTest.test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports  96a6c051 L2165-2219 873535f4fa5251f2  WT L2154-2208 873535f4fa5251f2  equal=True
test_console.py::ConsoleReadPathTest.test_an_EMPTY_report_nobody_shredded_is_not_called_shredded  96a6c051 L1265-1284 940aa4c0076c2d12  WT L1265-1284 940aa4c0076c2d12  equal=True
test_console.py::ConsoleReadPathTest.test_the_queue_sorts_by_the_LAWS_secondary_key  96a6c051 L1286-1320 a6e70bd4ec92d9d6  WT L1286-1320 a6e70bd4ec92d9d6  equal=True
ALL EQUAL 5
rc=0
```

**Pasted, engine:**
```
test_tranche_stop_law.py::TrancheStopLaw.test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE  96a6c051 L125-160 8b609a18e6abbc1c  WT L125-160 8b609a18e6abbc1c  equal=True
test_tranche_stop_law.py::TestTheScopeDisclosureAgainstTheReference._reference_sites  96a6c051 L412-423 d235d1e91295564f  WT L412-423 d235d1e91295564f  equal=True
test_tranche_stop_law.py::TestTheScopeDisclosureAgainstTheReference.test_the_REFERENCES_class_set_has_not_drifted_under_the_pin  96a6c051 L425-437 9937b5bb793f9e4a  WT L425-437 9937b5bb793f9e4a  equal=True
ALL EQUAL 3
rc=0
```

- **Re-run against the pushed shas.** I ran the same three proofs again, with REV set to `c02f1bad…`, `a462969e…` and `c5d3222f…`. They printed `ALL EQUAL 5`, `ALL EQUAL 5` and `ALL EQUAL 3`.
  - That command was piped through `tail`, so I cite only the printed line, never its exit status.

**The comments, comment lines only (notify branch).** The fold comments that conceded a property "met no σ and is not carried" now name the test that is RESTORED and carries it:
- `test_cascade_cancel.py`, formerly `:683-685` (the retried row's clock → `REPEATED_delivery_event`, O4) and `:699-700` (the duplicate bounce's log silence → `DUPLICATE_BOUNCE`, O3);
- `test_full_loop_rehearsal.py:683-684` (the "unclassified" reason → `UNCLASSIFIED`, O1);
- `test_living_loop.py:897-901`, where the order-only ponytail now names all four listed tests as restored: 4565's A5, B1's O1 and O2, and A5's N1b;
- `test_living_loop.py`, the N2 block: a note that `ROUTINE_by_day` is restored too, and #29's probe recorded under its `ponytail:` lines. The `ponytail:` lines themselves are left in place.

Every "E\* green" in those comments is attributed to door 4571's runs, which is where it was measured.

The mechanical check: `git diff -U0 | grep '^-' | grep -v '^-\s*#'` over the notify diff printed nothing. Added non-comment lines exist only inside the restored tests and `DAY`.

## 3 · Red first, then green, under O1–O9 (the door's own diffs, copied from `4571/sigma/`, sha16 equal to its report)

Each restored test was run alone on my bytes, under its σ and then without it. Driver: `sab.py`, with `SPINE_TEST_WORKER=4622`, `python3 -P`, and `PYTHONPATH` set to the worktree. The `**batch-deleted**` tag in these lines means the test is on door 4571's removed list at `e4b8af5e`; on my bytes it is restored. I relabelled the tag after this batch (§8).

```
RF-O1 [notify c2ed568c] ['Ran 1 test in 0.000s'] ['FAILED (failures=1)'] rc=1 wall=0.1s red=1
    FAIL test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED **batch-deleted** @ test_cascade.py:119 | AssertionError: unexpectedly None : an unclassified notice skipped quiet hours silently
   sigma packages/spine/notify/cascade.py diff ab4537398ecedbce file 67d2ee066a6818b1 -> f3565b5cd16274cb -> 67d2ee066a6818b1 restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O1 [notify c2ed568c] ['Ran 1 test in 0.000s'] ['OK'] rc=0 wall=0.1s red=0
RF-O2 [notify c2ed568c] ['Ran 1 test in 0.001s'] ['FAILED (failures=1)'] rc=1 wall=0.1s red=1
    FAIL test_cascade.Cascade.test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held **batch-deleted** @ test_cascade.py:198 | AssertionError: datetime.datetime(2026, 8, 8, 15, 0, tzinfo=datetime.timezone.utc) is not None : 08:01 local was treated as quiet hours
   sigma packages/spine/notify/cascade.py diff cc47cdb45a30ca16 file 67d2ee066a6818b1 -> 617414f0d1a9d1dc -> 67d2ee066a6818b1 restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O2 [notify c2ed568c] ['Ran 1 test in 0.000s'] ['OK'] rc=0 wall=0.1s red=0
RF-O3 [notify c2ed568c] ['Ran 1 test in 15.937s'] ['FAILED (failures=1)'] rc=1 wall=16.2s red=1
    FAIL test_cascade_cancel.CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN **batch-deleted** @ test_cascade_cancel.py:463 | AssertionError: Unexpected logs found: ["WARNING:packages.spine.api.app:email webhook: failed event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'failed' — §5.6a licenses no such rung, and a late contradiction
   sigma packages/spine/notify/send.py diff 571faa315673ec0d file 10034e354ba8202a -> 1e81edb14b4d47f7 -> 10034e354ba8202a restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O3 [notify c2ed568c] ['Ran 1 test in 15.519s'] ['OK'] rc=0 wall=15.9s red=0
RF-O4 [notify c2ed568c] ['Ran 1 test in 15.541s'] ['FAILED (failures=1)'] rc=1 wall=15.9s red=1
    FAIL test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL **batch-deleted** @ test_cascade_cancel.py:500 | AssertionError: datet[21 chars] 26, 7, 6, 15, 248717, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) != datet[21 chars] 26, 7, 6, 15, 242937, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) : the retry rewrote the row's clock
   sigma packages/spine/notify/send.py diff 133f63cb150ebb1c file 10034e354ba8202a -> 181fc5421183eb32 -> 10034e354ba8202a restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O4 [notify c2ed568c] ['Ran 1 test in 15.876s'] ['OK'] rc=0 wall=16.2s red=0
RF-O5 [console e163e359] ['Ran 1 test in 15.727s'] ['FAILED (failures=1)'] rc=1 wall=16.0s red=1
    FAIL test_console.ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue **batch-deleted** @ test_console.py:1213 | AssertionError: '<fixture uuid>' unexpectedly found in {… four fixture uuids …}
   sigma db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql diff 60b2ae13031e8381 file 3f09b1490d7938eb -> 7fe271c8b7447fdc -> 3f09b1490d7938eb restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O5 [console e163e359] ['Ran 1 test in 15.492s'] ['OK'] rc=0 wall=15.7s red=0
RF-O6 [console e163e359] ['Ran 1 test in 15.742s'] ['FAILED (failures=1)'] rc=1 wall=16.0s red=1
    FAIL test_console.ConsoleReadPathTest.test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update **batch-deleted** @ test_console.py:735 | AssertionError: '00000000-0000-4000-8000-000000000009' != '00000000-0000-4000-8000-000000000000'
   sigma db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql diff d2540c45098b280c file 3f09b1490d7938eb -> 753e8744312b223a -> 3f09b1490d7938eb restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O6 [console e163e359] ['Ran 1 test in 16.027s'] ['OK'] rc=0 wall=16.3s red=0
RF-O7 [console e163e359] ['Ran 1 test in 15.538s'] ['FAILED (failures=1)'] rc=1 wall=15.8s red=1
    FAIL test_console.ConsoleReadPathTest.test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports **batch-deleted** @ test_console.py:2206 | AssertionError: datet[21 chars] 26, 7, 7, 53, 283581, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) != datet[21 chars] 26, 7, 7, 53, 282635, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) : the row reports when the REPRESENTATIVE arrived, not when the
   sigma db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql diff 44c60d7a85fd176c file 3f09b1490d7938eb -> 8c9cc051088166f1 -> 3f09b1490d7938eb restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O7 [console e163e359] ['Ran 1 test in 15.519s'] ['OK'] rc=0 wall=15.7s red=0
RF-O8 [console e163e359] ['Ran 1 test in 15.394s'] ['FAILED (failures=1)'] rc=1 wall=15.6s red=1
    FAIL test_console.ConsoleReadPathTest.test_an_EMPTY_report_nobody_shredded_is_not_called_shredded **batch-deleted** @ test_console.py:1281 | AssertionError: True is not false : an empty report NOBODY shredded is being reported as a member exercising a right
   sigma db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql diff 2a1906d272b78b2e file 3f09b1490d7938eb -> 5e6e9f403f7209dd -> 3f09b1490d7938eb restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O8 [console e163e359] ['Ran 1 test in 15.417s'] ['OK'] rc=0 wall=15.6s red=0
RF-O9 [console e163e359] ['Ran 1 test in 15.482s'] ['FAILED (failures=1)'] rc=1 wall=15.8s red=1
    FAIL test_console.ConsoleReadPathTest.test_the_queue_sorts_by_the_LAWS_secondary_key **batch-deleted** @ test_console.py:1316 | AssertionError: Lists differ: [<two fixture uuids, arrival order>] != [<the same two, the law's order>]
   sigma packages/spine/console/queue.py diff 2e9786eed39127fb file 47af37566cc272cb -> a9b8dc15d9277c56 -> 47af37566cc272cb restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-O9 [console e163e359] ['Ran 1 test in 15.517s'] ['OK'] rc=0 wall=15.8s red=0
```

- **All nine are red under their σ and green without it.** Every σ was restored to HEAD's blob.
- **Elisions.** The only edits to the pasted lines are the fixture UUIDs in the RF-O5 and RF-O9 failure messages. They are the tests' own generated ids, elided as marked.
- **Two notes on these runs.**
  - `porcelain_empty=False` is expected here: the restorations were uncommitted while I measured. The driver's invariants are that the porcelain snapshot is equal before and after, and that the σ target's blob equals HEAD's before and after. The base worktree must also be clean.
  - O1–O4 were run before the notify comment edits and before #1's restoration. The four functions' bytes are unchanged since then; §2's proof covers them.

The same was done for the three A5 restorations, on my bytes:
```
RF-N1b [notify c2ed568c] ['Ran 1 test in 0.002s'] ['FAILED (failures=1)'] rc=1 wall=0.1s red=1
    FAIL test_cascade.Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback **batch-deleted** @ test_cascade.py:113 | AssertionError: 'staggered' not found in '' : the stagger leg's clock is unexplained — an operator sees a wait and a blank
   sigma packages/spine/notify/cascade.py diff 8a0fd482d8d989ed file 67d2ee066a6818b1 -> 7af80ad98d4974ca -> 67d2ee066a6818b1 restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-N1b [notify c2ed568c] ['Ran 1 test in 0.000s'] ['OK'] rc=0 wall=0.1s red=0
RF-E7 [engine b7bc2e7f] ['Ran 1 test in 0.001s'] ['FAILED (failures=1)'] rc=1 wall=0.4s red=1
    FAIL test_tranche_stop_law.TrancheStopLaw.test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE **batch-deleted** @ test_tranche_stop_law.py:153 | AssertionError: Lists differ: ['120: from packages.spine.tests import db_util  # noqa: F401'] != []
   sigma packages/spine/tests/corpus_harness.py diff c95dbaee2f9765d2 file 36657fe8af7b67c4 -> 1b6b550c0ed227da -> 36657fe8af7b67c4 restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-E7 [engine b7bc2e7f] ['Ran 1 test in 0.001s'] ['OK'] rc=0 wall=0.3s red=0
RF-E8 [engine b7bc2e7f] ['Ran 1 test in 0.017s'] ['FAILED (failures=1)'] rc=1 wall=0.4s red=1
    FAIL test_tranche_stop_law.TestTheScopeDisclosureAgainstTheReference.test_the_REFERENCES_class_set_has_not_drifted_under_the_pin **batch-deleted** @ test_tranche_stop_law.py:430 | AssertionError: 12 != 13 : `corpus_harness.disagreements` gained or lost a disagreement class. …
   sigma packages/spine/tests/corpus_harness.py diff f6428c5e195bd64a file 36657fe8af7b67c4 -> 5347011dca97f9e2 -> 36657fe8af7b67c4 restored(=HEAD blob)=True porcelain_unchanged=True porcelain_empty=False
GF-E8 [engine b7bc2e7f] ['Ran 1 test in 0.016s'] ['OK'] rc=0 wall=0.4s red=0
```
The E7 and E8 runs used `sab_nodb.py`. It is `sab.py` with `rm()` made a no-op, so a DB-free run beside my DB batch could never remove that batch's container. `test_tranche_stop_law` starts no database: `grep db_util|start_db` finds only a docstring mention.

## 4 · The A5 table

- **The method (the doors' own).**
  - One σ of the deleted test's assertion class, as a one-hunk diff (hashes below; the diffs are in `sigma/`).
  - The deleted test alone at `96a6c051` under the σ (the "base" run).
  - Where that run was red, the reach set at the share tip, run with the restorations in place.
  - The reach set is the **30 E\* modules present at `96a6c051`**: door 4571's 31 less `test_journey_4_maintainer_recovers`, which lands after `96a6c051`. To them I added every module that `git grep -lE <pattern> -- 'packages/spine/tests/test_*.py'` finds in that tip.
  - Where the base run was green, the σ gives the test no signal and the act is determined, so no reach set was run.
- **The control.** One no-σ run of all 13 Python rows at the base: `A5CTRL-base [base 96a6c051] ['Ran 13 tests in 79.879s'] ['OK']`.
- **The reach patterns.**
  - N1, N1b, N29: `run_send|resume_send|release_deferred|plan_channels|_drive_queued|beat\(|dispatch_notice|notify\.send|notify\.cascade|/dispatch` (48 modules).
  - #45: E\* only (30). §7 explains.
  - E6: `session/harness|"harness"` (32 modules).
  - E7: `corpus_harness` (34 modules).
  - E8: `corpus_harness|disagreements` (34 modules).
  - E5, E9 and E12 needed no reach, because their base runs were green.

| row | σ (file · the hunk · diff sha16) | the deleted test alone at base under σ | reach set under σ | act |
|---|---|---|---|---|
| **notify #1** `test_cascade.Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback` | **A5-N1** `notify/cascade.py:204` `if deferred is not None and reason is None:` → `if deferred is None and reason is None:` · `3b93c129a59910a6` | `Ran 1 test in 0.001s` `FAILED (failures=1)` @`:110` "'staggered 0 min behind…' is not None : an immediate leg carries a reason…" | notify tip, 48 mod: `Ran 745 tests in 950.422s` `FAILED (failures=1)`. The red is kept, not E\*: `test_cascade.Cascade.test_ELEVATED_overrides_BY_RULING_and_carries_no_uncertainty` @`:133` | Not decisive. The σ broke two properties at once (the immediate leg's None, and the stagger leg's text), and the kept ELEVATED test refuses the first. So a second σ cut the stagger half alone ↓ |
| notify #1, second σ | **A5-N1b** `notify/cascade.py:205-207` the stagger reason `(f"staggered {…} min "…)` → `None` · `8a0fd482d8d989ed` | `Ran 1 test in 0.003s` `FAILED (failures=1)` @`:113` "'staggered' not found in '' : the stagger leg's clock is unexplained" | notify tip, 48 mod: `Ran 745 tests in 934.962s` `OK`. **Nothing red** | **RESTORED** (with `DAY`) |
| **notify #29** `test_send_deferral.Deferral.test_the_WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED` (the `queued` state after a resume) | **A5-N29** `notify/send.py:923` `deferred_until <= now()` → `deferred_until <= now() + interval '1 day'` · `0f048cdff173a76a` | `Ran 1 test in 16.258s` `FAILED (failures=1)` @`:154` (the held row was sent) | notify tip, 48 mod: `Ran 745 tests in 939.608s` `FAILED (failures=7)`. **Two E\*:** `test_living_loop…ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` @`:925` and `…EXPIRED_APOLOGY_NEVER_FLIES…` @`:1399`. Plus `test_cascade_wire` ×2, `test_revoked_during_hold`, `test_send_deferral…A_HELD_ROW_IS_RELEASED…` and `test_stop_during_hold` | **stays folded** (REDUNDANT with the living loop). By reading, no one-hunk σ reaches the `queued` line without the send (§7) |
| **console P22** `test_console_lexicon…DELIBERATELY_RAW_set_is_PINNED_to_these_three` | **A5-P22** `web/src/console/lexicon.ts` drops `'notice_state:pending_approval': …` · `c7a7784e7d0d2651` | `Ran 1 test in 0.000s` `OK` (green) | not run: no signal | **stays deleted** ("nothing caught"). It reads only its module's own constant |
| **console P24** `…RULED_RAW_set_is_PINNED_to_these_two` | **A5-P24** `lexicon.ts` gains `'urgency:routine': 'routine',` · `51a6d3f31b244286` | `Ran 1 test in 0.000s` `OK` | not run | **stays deleted** (same reason) |
| **console P50** `test_console_panel_sentences…every_UNRULED_SURFACE_carries_its_REASON` | **A5-P50** `web/src/console/Ledger.tsx` loses `' — the record cannot prove itself here. The export below still '` · `13947f51bd88bba1` | `Ran 1 test in 0.000s` `OK` | not run | **stays deleted** (reads only `UNRULED_SURFACES`, a test-module constant) |
| **console P58** `test_member_surface_floor…this_guard_DISCLOSES_its_own_limit` | **A5-P58** `web/src/router.tsx` root route drops `<SafetyLine />` · `dd8e37879ea6b280` | `Ran 1 test in 0.000s` `OK` | not run | **stays deleted** (reads only its own header) |
| **console V044** (vitest) `CaseRoom › §5.6 … shows the act on a draft and on a re-touched pending_approval` | **A5-V044** `web/src/console/CaseRoom.tsx:374` `APPROVABLE = ['draft', 'pending_approval']` → `['draft']` · `627381de6da3c432` | `npm --prefix <base>/web test -- src/console/CaseRoom.test.tsx -t "…"`: `Tests  1 passed \| 68 skipped (69)`, rc 0 (green; control the same) | (run anyway, before the base result was known) console tip, the whole vitest suite: `Tests  3 failed \| 277 passed (280)`. All three are kept `CaseRoom` cases (D-078), e.g. `offers the refusal on pending_approval`. Control: `Tests  280 passed (280)` | **stays deleted** ("nothing caught"). Its `.signhold` selector is also met by the RefusePanel's hold (`CaseRoom.tsx:779`, rendered on `REFUSABLE` states, `:938`); the kept case at `CaseRoom.test.tsx:759` reads `.theact:not(.refuseact) .signhold` and goes red |
| **console #45** `test_verification.Attestation.test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge` | door 4571's **O10**, copied (`A5-45-O10…`) · `e67c4a5306e92c32` (applies at `96a6c051`, `git apply --check` rc 0) | `Ran 1 test in 16.090s` `FAILED (errors=1)` @`:125` `ValueError: a live notice holds the resolve edge` | console tip, the 30 E\* modules: `Ran 514 tests in 597.590s` `FAILED (failures=1)`. The red is **E\* journey 2**: `test_journey_2_operator_accepts…` @`:583` `409 != 200`. Control without σ: `Ran 1 test in 18.831s` `OK` | **stays deleted, naming journey 2** |
| **engine 5** `test_criteria_expand…A_REPEATED_SEED_IS_ONE_SEED` | **A5-E5** `criteria/expand.py:339` `frontier = list(seen.values())` → `[seen[s] for s in seeds if s in known]` · `de6f7f821d9377da` | `Ran 1 test in 15.444s` `OK` (green) | not run | **stays deleted**. `reached` is keyed by node whatever the frontier holds |
| **engine 6** `test_adapter_sources…test_the_adapter_directory_is_there` | **tree σ, not a hunk**: `session/harness/` renamed aside for the run, restored after (`treesab.py`; `git diff --quiet HEAD -- session/harness` rc 0 after) | `Ran 1 test in 0.000s` `FAILED (failures=1)` | engine tip, 32 mod: `Ran 728 tests in 634.670s` `FAILED (failures=2)`. Both reds are kept siblings in its own module: `test_every_claim_carries_a_source` and `test_the_population_is_the_whole_section`. No E\* red. Control without σ: `Ran 16 tests in 0.021s` `OK` | **stays deleted** (redundant with its kept siblings) |
| **engine 7** `test_tranche_stop_law.TrancheStopLaw.test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE` | **A5-E7** `packages/spine/tests/corpus_harness.py:120` gains `from packages.spine.tests import db_util  # noqa: F401` · `c95dbaee2f9765d2` | `Ran 1 test in 0.001s` `FAILED (failures=1)` @`:153` | engine tip, 34 mod: `Ran 865 tests in 687.887s` `OK`. **Nothing red** | **RESTORED** |
| **engine 8** `…TestTheScopeDisclosureAgainstTheReference.test_the_REFERENCES_class_set_has_not_drifted_under_the_pin` | **A5-E8** `corpus_harness.py:2153-2156` `disagreements()` loses its `degraded` class (4 lines) · `f6428c5e195bd64a` | `Ran 1 test in 0.015s` `FAILED (failures=1)` @`:430` `12 != 13` | engine tip, 34 mod: `Ran 865 tests in 690.375s` `OK`. **Nothing red** | **RESTORED** (with `_reference_sites`) |
| **engine 9** `test_graph_release…a_CONJECTURE_must_say_how_it_was_PRODUCED` | **A5-E9a** `0036:105` `OR (method_model IS NOT NULL AND confidence IS NOT NULL)` → `OR TRUE` · `9bcd1c15246dc807`; and **A5-E9b** `0037:41` `OR expiry IS NOT NULL` → `OR TRUE` · `8a26578d3e01adbe` | E9a `Ran 1 test in 15.354s` `OK`; E9b `Ran 1 test in 15.420s` `OK` (both green) | not run | **stays deleted**. Each CHECK alone refuses the bare conjecture: door 4571's A4 two-layer reading, now measured |
| **engine 12** `test_freeze…an_ON_CONFLICT_DO_NOTHING_records_NOTHING` | **A5-E12** `0083:239` `IF TG_WHEN = 'AFTER' THEN` → `IF TG_WHEN = 'AFTER' OR TG_OP = 'INSERT' THEN` · `27f2b32716905ea2` | `Ran 1 test in 15.726s` `OK` (green) | not run | **stays deleted**. No seat on `spine.send_policy` fires for an INSERT, so the episode branch is unreachable from `DO NOTHING` in one hunk (door 4569's reading; A4) |

- **The σ line numbers** are read from each diff's `@@` header and context at `96a6c051`. Every σ run printed `restored(=HEAD blob)=True porcelain_unchanged=True`; the lines are in §3 and `a5base.out`, `a5reach1.out` and `a5reach2.out`.
- **Rows restored unprobed: none.** All 14 rows were probed within the window.
- **N29's reach reds are the σ's, not the tip's.** A control of the five red modules at `c02f1bad` without σ gave `Ran 51 tests in 96.356s` `OK` (`CTRL-N29-notify`).
- **Fixture values.** The pasted N29 and base lines carry fixture phone values of the tests' own 555-01xx form. I leave them in the run logs and do not copy them here.

## 5 · Module runs, archmap and check_landing, per branch

**Module runs.** One process each, with `SPINE_TEST_WORKER=4622`, container `spine-intake-test-pg-4622` removed before and after, `python3 -P` and `PYTHONPATH` set to the worktree.
- **notify:** `test_cascade test_cascade_cancel test_full_loop_rehearsal test_living_loop test_tenancy_guard test_suite_integrity test_capability_ledger` → `Ran 74 tests in 106.631s` / `OK` / `rc=0`.
- **console:** `test_console test_tenancy_guard test_suite_integrity test_capability_ledger` → `Ran 74 tests in 57.561s` / `OK` / `rc=0`.
- **engine:** `test_tranche_stop_law test_suite_integrity test_capability_ledger` → `Ran 51 tests in 26.506s` / `OK` / `rc=0`.
  - None of these three modules starts a database, so the tenancy guard (which needs one) was not added to this DB-free run.
  - This commit adds no SQL.

**`python3 -P <wt>/tools/archmap.py --check`** (with `PYTHONPATH` set to the worktree). On each of the three it printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.

**`python3 -P <wt>/evals/check_landing.py --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD`**, run as its own command, with the exit status read in the same command and the push issued separately afterwards:
```
notify:  check_landing: base 96a6c05129f7  head HEAD  3 commit(s)  7 path(s)
         • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
         • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
         • trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
         • digests: ✓ 0 claim(s) added, 0 checkable against the tree
         • person-data: ✓ clean over 118 added line(s) in 4 file(s) (…)
         check_landing: ✓ all five checks clean
         exit=0
console: check_landing: base 96a6c05129f7  head HEAD  2 commit(s)  15 path(s)
         … sealed ✓ · append-only ✓ · trailers ✓ 2 commit(s) · digests ✓ · person-data: ✓ clean over 157 added line(s) in 8 file(s) (…)
         check_landing: ✓ all five checks clean
         exit=0
engine:  check_landing: base 96a6c05129f7  head HEAD  4 commit(s)  17 path(s)
         … sealed ✓ · append-only ✓ · trailers ✓ 4 commit(s) · digests ✓ · person-data: ✓ clean over 124 added line(s) in 9 file(s) (…)
         check_landing: ✓ all five checks clean
         exit=0
```
The full outputs are in `check_landing_{notify,console,engine}.out`. Each branch was pushed only after its exit 0 was read.

## 6 · The register paragraphs (to replace the three share sub-bullets of the batch's entry)

- **Engine (G2a G2b G7 G6a G5 G3a; maker 4557, refused by door 4569, cured twice by maker 4574, re-checked SAFE by door 4582, probed after bypass door 4571's A5 by maker 4622):**
  - The share now removes **20 tests in 13 modules: 13 deleted and 7 folded**. It restores **9** byte-equal to `96a6c051`: maker 4574's 7, and rows 7 and 8 of A5.
  - The two are `test_tranche_stop_law…BY_PATH_LOAD…` and `…REFERENCES_class_set…` (with its helper `_reference_sites`).
    - Each is red alone at the base under one σ in `packages/spine/tests/corpus_harness.py`: the harness gaining an import of the tests package; `disagreements()` losing its `degraded` class.
    - Each has a 34-module reach set green under it (`Ran 865`).
    - That file is test-support tooling that `evals/tranche/run_tranche.py` loads by path, not product. The two are restored in the safe direction, and whether a tooling σ confers signal is the hand's reading.
  - A5's rows 5, 6, 9 and 12 were each probed and stay deleted:
    - 5 and 12 stay green alone under their σ;
    - 9 stays green under each of two σ, one per CHECK. That is door 4571's A4 two-layer reading, measured;
    - 6 goes red alone under a tree σ (the adapter directory renamed aside), and its reach set is red on two kept tests of its own module.
  - The entry's "1 test strengthened" is maker 4574's count and is untouched here (not re-derived).
  - Rows restored unprobed: none.
  - Arithmetic: 29 = 20 + 9.
- **Notify (G3b; maker 4554, refused by door 4565, cured by maker 4573, re-checked SAFE by door 4576, restored again after bypass door 4571 by maker 4622):**
  - The share now removes **7 tests in 4 modules: 5 folded and 2 deleted naming E**. It restores **9** byte-equal to `96a6c051`:
    - maker 4573's 4 after door 4565;
    - the 4 that door 4571's B1 found refused before the batch only by the folded test and after it by nothing. These are #2 `UNCLASSIFIED` (O1), #4 `OUTSIDE_the_window_by_MINUTES` (O2), #13 `DUPLICATE_BOUNCE` (O3) and #15 `REPEATED_delivery_event` (O4);
    - A5's #1 `ROUTINE_by_day` (σ A5-N1b, the stagger leg's reason set to None). It is red alone at the base, and its 48-module reach set is green (`Ran 745`).
  - A5's #29 `WIRE_REFUSES` was probed (σ A5-N29) and stays folded: the living loop's two E\* tests go red under it.
  - The fold comments that conceded a property "not carried" now name the restored test that carries it.
  - Rows restored unprobed: none.
  - Arithmetic: 16 = 7 + 9.
- **Console (G4a G4b G8 G3a; maker 4556, door 4570 SAFE, restored after bypass door 4571 by maker 4622):**
  - The share now removes **22 tests (21 Python in 11 modules, and 1 vitest): 10 folded, 7 deleted naming E, and 5 "nothing caught"**. It restores **5** byte-equal to `96a6c051`.
  - **The 7 deleted naming E:**
    - maker 4556's 5;
    - `test_the_queue_is_NOT_EMPTY…`, naming journey 1 under doctrine §8.9, on door 4570's `LIMIT 0` σ;
    - #45 `IN_FLIGHT`, naming journey 2, on door 4571's O10, re-driven by maker 4622 at the share tip (journey 2 red at `:583`).
  - **The 5 "nothing caught":** V044, P22, P24, P50 and P58. Each was probed by one σ of its assertion class and stays green alone under it. P22, P24, P50 and P58 read no product byte. V044's selector is met by the refusal act's hold.
  - **Door 4570's A1, copied:** "'Nothing caught' is not true of the six `ConsoleReadPathTest` deletions (#10-#15) under the doctrine's own definition", and "The register entry must not record these six as 'nothing caught' measured without this qualification."
  - **Beside it, door 4571's O5–O9.** The five queue σ break:
    - the terminal list (`merged`);
    - the representative's tiebreak;
    - the card's longest wait;
    - an empty report read as shredded;
    - the law's secondary sort.

    Before the batch, each was refused only by one of those deleted tests. At the tip, each was refused by nothing in the 14 modules that name the queue, journey 1 among them (`Ran 281 … OK`, door 4571's §3a). Those five tests are restored; each is red alone on maker 4622's bytes under its σ.
  - Rows restored unprobed: none.
  - Arithmetic: 27 = 22 + 5.
- **In all** (my arithmetic, over the makers' counts as they stand):
  - 56 tests removed or folded: front 7 + engine 20 + notify 7 + console 22;
  - 54 restored byte-equal: 31 + 9 + 9 + 5.
  - Check: 68 − 12 = 56.

## 7 · What I could not measure, or did not do, and why

- **The reach sets are not the whole suite.** They are the E\* modules present at `96a6c051` plus a text grep. A test that reaches the sabotaged code by a path the grep does not see would escape, which is door 4571's own ceiling. I ran no full suite under any σ; that is the full oracle, beyond the never-line.
- **#45's reach was E\* only (30 modules).** The grep part (`verification|attest|resolve_verified`, 28 more modules) was not run. E\* was already red on journey 2, so the act was determined.
- **Rows whose base run was green got no reach run:** P22, P24, P50, P58, V044, E5, E9a/b and E12. V044's vitest reach was run only because it ran before the base result was known. For these rows I establish "this σ gives no signal", not "no σ gives signal". Each row got one σ of its class; row 9 got two.
- **The four test-module pins (P22, P24, P50, P58) have no product byte in their C(T),** by reading their assertions: each reads a constant, or the header, of its own module. The product σ I cut beside each could not have reddened them. That is doctrine §8.6's reading, confirmed by run and not changed by me.
- **Row 6's σ is a tree operation** (a directory renamed aside), not a one-hunk diff. There is no one-hunk product σ for "a directory exists". Its reds are kept tests of its own module, not E\*. The act (stays deleted) follows the brief's reach-set rule. By S2 alone, which counts only E\* reds, the row would read otherwise, and doctrine §8.9 records that the hand has not ruled whether kept non-E\* tests confer no signal. The same is true of **V044**: the kept vitest cases that go red are not E\*, and E\* holds no vitest. But V044 is green alone under its σ, so it has no signal from that σ either way. A σ that removes both acts would take two hunks (`CaseRoom.tsx:374` and `:660`); I did not cut it.
- **Rows 7 and 8 were restored on a σ in `packages/spine/tests/corpus_harness.py`,** the reference harness `evals/tranche/run_tranche.py` loads by path. It is tooling, not product, and there is no product byte in either assertion's reach. I restored them by the brief's rule in the safe direction. Whether a tooling σ confers signal is a reading for the hand; the investigator's G7 "firm" row said nothing caught.
- **#29's `queued` line alone.** By reading `send.py:_drive_queued`, a resume moves a held row only through the drive's own SELECT, which either sends the row or withholds it. No trigger moves `delivery_projections` (`grep -l 'UPDATE spine.delivery_projections' db/migrations/*.sql` is empty). So no one-hunk σ reddens the `queued` line without the send. The one σ I cut sends the row, and the living loop refuses it. This is not run beyond that σ.
- **O1–O4 "nothing in E\*" on my bytes: not re-run by me.** The notify comments attribute it to door 4571's runs (48 and 34 modules at `e4b8af5e`).
- **The measurements are per share tip,** not the combined batch. Another share's deletions are present in each tip's reach set. None of the reds I counted is on door 4571's removed list: the driver tags such reds, and none was tagged except the restored tests themselves.
- **Door 4571's O6 is probabilistic** by the restored test's own account (4/5). It went red in my one RF-O6 run; that it always does is not established.
- **Environment.** Local `python3` 3.14.3 on macOS; CI pins 3.12 (THE_HANDOFF §3.13). The combined batch at current main (`origin/main` = `7d940962…` at my fetch) was not measured. The landing branch is the hand's to re-cut.
- **The sixth `ConsoleReadPathTest`** (`…NOT_EMPTY…`) stays deleted on door 4570's `LIMIT 0` measurement. I did not re-drive it.
- **The register entry file** (`…/scratchpad/register-entry-batch.md`) was not edited. The brief asks for the paragraphs in the report (§6), and the file is the hand's.

## 8 · Slips and departures, disclosed

- **The worktree the brief did not name.** I created a fourth worktree, `…/batch-base-4622` (detached at `96a6c051`), to run the deleted tests at the base. The brief's method needs a base, and I would not check the base out inside a share worktree. It was clean at the end and removed (`git worktree remove`, rc 0).
- **The engine worktree was created before any row was known to need a commit,** because the probes' reach sets had to run at the engine tip. A commit did follow (rows 7 and 8).
- **`npm --prefix <wt>/web ci`** (from the tracked lock, network) ran in the base and console worktrees for V044, as door 4570 did. Both exited 0. `web/node_modules` is ignored by `web/.gitignore`, and porcelain stayed empty.
- **A zsh slip.** One `mk` batch put the driver call in a variable (`$M`). zsh did not word-split it, so every call failed with "no such file or directory" and nothing was written. I re-ran the calls through a function.
- **The first σ for notify #1 (A5-N1) broke two properties at once.** Its reach red came from the property a kept test already witnesses. I cut a second, stagger-only σ (A5-N1b) and applied the rule to it. Both runs are in §4. This is a method choice, disclosed as one.
- **Driver edits between batches.**
  - After the red-first batch, I edited `sab.py` so its `**batch-deleted**` tag skips my nine restored tests.
  - Before the controls, I added an assertion that a committed share tip must be clean.
  - Neither edit was made while a run was in flight.
  - The tag on the RF-N1b, RF-E7 and RF-E8 lines still reads `**batch-deleted**`, because those three were not in my exclusion list. The tag means "on door 4571's removed list", not "absent here".
- **Commit messages write "sigma" for σ**, to keep the bodies ASCII-safe. Nothing else differs.
- **No `cd` and no `&` chains.** Every command used absolute paths and `git -C`. Every push was a separate command after `check_landing`'s exit status was read. No pipe decided a push.
- **Containers.** I removed only `spine-intake-test-pg-4622`, and touched no other worker's container. At the end, `docker ps -a --format '{{.Names}}' | grep -c 'pg-4622'` printed `0`.
- **Walls.** Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault was opened. My one repo-wide `git grep` (for the engine test names) carried the three wall exclusions. No sealed path was edited, even as a σ; `check_landing` reports the sealed set untouched on all three.

## 9 · Cost

- **Tokens:** about 0.42 M. The context counter read 15,000,000 at the brief and about 14,580,000 at this writing; that is the counter's granularity, not a billing figure.
- **Tool uses:** about 120, counted by hand, so an estimate.
- **Wall time:** 06:57:49Z (the first command's `date`) to about 08:57Z, about 2 h.
- **Machine time:**
  - by the 54 run records' `wall` fields, **6025.1 s (100.4 min)**, serial on worker 4622;
  - plus the three module runs (106.6 s, 57.6 s and 26.5 s) and two `npm ci` installs.
  - The seven reach sweeps were E7 688.8 s, E8 691.3 s, E6 635.6 s, #45 598.4 s, N1 951.3 s, N29 940.5 s and N1b 935.9 s.
- **Agents spawned:** none. **Delegated:** nothing.

## §8 · door 4627's A1 and A2 (appended after the report above; the coordinator's follow-up)

**The result, first.** A1 is cured in one commit on the console share, in docstring lines only. **A2 is not in that commit, and cannot land on that branch at its right place.** At `a462969e` (on `96a6c051`), `exchange/TESTING_DOCTRINE.md` has 109 lines and ends at §8.7; §8.8 and §8.9 exist only on main. Main's first 109 lines equal the branch's byte for byte (`diff` rc 0), so an append at the branch's end would sit under §8.7's heading. It would also conflict at the re-cut. `git merge-file -p <main 47c82414> <branch a462969e> <branch + bullet>` returned `conflicts=1` at merged line 110, where both sides add after line 109. The bullet is therefore prepared against main's bytes, ready for the landing's records commit; it is pasted below. The numstat is one file, not the two the message expected.

**The commit.**
- Branch `claude/batch-console-4556`. Built on `a462969e8fa8b3a81fe1f65516a79698b22f9f46`, by sha: the worktree was detached there, and `git ls-remote` read `a462969e…` before the commit.
- **`d713d39eac0ff0cd280619a772595ebfe672dd88`**, pushed as `a462969e..d713d39e  HEAD -> claude/batch-console-4556`. `ls-remote` then read `d713d39e…`.
- Numstat: `8	3	packages/spine/tests/test_verification.py`. The file is now 1033 lines, sha256 `57e7b3028c2fc17c`.
- The 11 changed lines are the header sentence only. The file still parses (`ast.parse`), and nothing else in it moved (`git diff -U0` shows the one hunk, at `@@ -64,3 +64,8 @@`).
- The same three trailers as my other commits. `check_landing` parsed them.
- Revert: `git revert d713d39eac0ff0cd280619a772595ebfe672dd88`.
- `git status --porcelain` afterwards: 0 lines.

**A1: the sentence as it now reads** (module docstring, `test_verification.py:64-71`):
```
**2026-09-25, ruling 99's deletion batch; corrected 2026-09-26:** property
7's witness (`test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge`)
was deleted and the deletion stands, but not as "nothing caught". Door
4571's one-hunk σ O10 (`verification.py`: a live notice refuses the resolve
edge) reddens it, and E* journey 2 refuses O10 as well — its attest after
the work order closes answers 409, not 200
(`test_journey_2_operator_accepts`). It is DELETE naming journey 2; this
file no longer holds a witness of property 7.
```
- **I read the cited line before writing, and left its number out of the docstring.** In `test_journey_2_operator_accepts.py` the assertion `self.assertEqual(self.client.post(attest, json=vouched).status_code,` / `200)` stands at `:583` at `a462969e`. At `e4b8af5e` and on `origin/main` `47c82414` it stands at `:585` (`grep -n` over the three refs). A `:583` in the docstring would be false once the batch lands on main, so the docstring names the test and the assertion instead.
- **The red itself is measured**, not read:
  - my `A5R-45` at `e163e359`: `test_journey_2_operator_accepts.py:583`, `409 != 200`;
  - door 4627's re-drive at `a462969e`.
- **The hunk re-cuts cleanly.** Main's own changes to this file since `96a6c051` begin at line 78 (`@@ -78,16 +78,21 @@`), below this hunk's context.

**A2: the bullet, for the end of §8.9 on the landing branch.** It is an append after main's line 151; no existing line moves. The IST stamp was computed from the clock inside the command that wrote the text.
- *Correction under the bullet "What this changes for the deletion batch (ruling 110)" above (line 149), 2026-09-26 14:58 IST (door 4627's A2; maker 4622, the console share's restorer):* of that bullet's six `ConsoleReadPathTest` deletions, **five are restored and one stays DELETE naming journey 1.** Bypass door 4571 (B1; FINDINGS 5–9) cut a one-hunk σ of each deleted test's own assertion class — O5–O8 in `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql`, O9 in `packages/spine/console/queue.py` — and found each refused at the base only by the deleted test, and at the tip by nothing in the 14 modules that name the queue, journey 1 among them (`Ran 281 tests … OK`, its §3a). Maker 4622 restored the five byte-equal to `96a6c051` (`claude/batch-console-4556` at `a462969e`), each red alone under its σ and green without; door 4627 re-drove them on that commit and passed it SAFE. The five: `test_TERMINAL_cards_are_not_in_the_operators_work_queue` (O5, `merged` left off the terminal list), `test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update` (O6, the representative's tiebreak dropped), `test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports` (O7, the row takes the representative's arrival), `test_an_EMPTY_report_nobody_shredded_is_not_called_shredded` (O8, an empty report read as shredded) and `test_the_queue_sorts_by_the_LAWS_secondary_key` (O9, the queue sorted by report arrival). The one that stays is `test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards`: door 4570's `LIMIT 0` σ (its A1) is refused at the tip by journey 1 and by kept `test_console` tests, so the bullet's reading holds for it alone. Door 4570's A1 had said the six were not "nothing caught"; journey 1's admission answered it for the gross σ only, and door 4571's O5–O9 are the properties it did not reach.

- **The patch.** On main's bytes it is `…/scratchpad/4622/a2/doctrine-8.9-append.patch`: one hunk, 0 removed lines, sha256 `efd867b5d507deff`.
  - `git apply --check` against a copy of `47c82414`'s file: rc 0. The result is 152 lines.
  - The bullet alone is `…/a2/bullet.md`, sha256 `717d6d8fe54a0645`.
- **Its figures are copied from the doors' reports.** Door 4571 gives FINDINGS 5–9, §3a's `W-O5…W-O9` rows at `Ran 281 tests … OK` over 14 modules, and "holds for the gross σ only". Door 4570 gives A1. Door 4627 gives its §3 and the verdict SAFE.
- **Where it goes is the landing cut's to decide.** If the hand would rather it rode on the console share anyway, it can only go at the file's end there (under §8.7), and it conflicts at the re-cut as shown.

**Runs.** One process each; `SPINE_TEST_WORKER=4622`; container `spine-intake-test-pg-4622` removed before and after; `python3 -P` with `PYTHONPATH` set to the worktree.
- **The tip's bytes:** `python3 -P -m unittest packages.spine.tests.test_verification` → `Ran 19 tests in 17.073s` / `OK` / `rc=0`. Run on the working tree just before the commit. The committed blob is the one I ran, and porcelain is 0 after the commit.
- **`git grep -l TESTING_DOCTRINE packages evals tools`** prints only `packages/spine/tests/test_journey_5_verifier_establishes.py`. There, and in `test_journey_4_maintainer_recovers.py` on main, the name is a docstring mention (`:13`, `… (TESTING_DOCTRINE.md §2's model).`), not a read of the file.
  - A wider `git grep -i 'doctrine\.md|"TESTING|TESTING_'` found no reader either.
  - **No test module reads the doctrine, so none was run for it.**
- **`python3 -P tools/archmap.py --check`** → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.
- **`python3 -P evals/check_landing.py --base a462969e8fa8b3a81fe1f65516a79698b22f9f46 --head HEAD`**, run as its own command, with the exit status read directly, before the push:
```
check_landing: base a462969e8fa8  head HEAD  1 commit(s)  1 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 8 added line(s) in 1 file(s) (…)
check_landing: ✓ all five checks clean
exit=0
```
- **The container is gone.** `docker ps -a --format '{{.Names}}' | grep -c 'pg-4622'` → `0`.

**Slip, disclosed.** The command that wrote the bullet and ran `git merge-file` carried `cd /dev/null 2>/dev/null;` in its chain: the §3.20 shape, which the brief forbids. It could not change directory, since `/dev/null` is not one. Every path in that command was absolute, it wrote only under my scratch, and it touched no repository. It was my error, and it did no harm I can find.

**What I did not do.**
- I did not commit A2 on the share branch, for the reason given at the top of this section.
- I did not edit any existing doctrine line, or any other file in `test_verification.py`.
- I did not re-run door 4627's or my own O10 journey-2 red for this commit. The commit moves only docstring lines.

**Cost of this follow-up.**
- **Tokens:** not measured. The context counter this session shows read the same (14,554,493) on every call of this round, so I cannot give a figure.
- **Tool uses:** 23, counted from my transcript, this append and the hand-back included.
- **Wall time:** 09:26:03Z (the first command's `date`) to about 09:31Z, about 5 min.
- **Machine time:** one module run (17.1 s) and the archmap and check_landing runs.
- **Agents spawned:** none.
