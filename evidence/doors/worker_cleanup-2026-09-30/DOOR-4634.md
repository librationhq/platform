*Landed copy: 7 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Worker seams cleanup — independent DOOR 4634

Verdict: **SAFE within the bounded ordinary test-resource cleanup review.**

Blocking findings: none. Advisory: retain both source commits to preserve the red-first history; the source commits and this report are not a capability completion, landing, or CI result. No ledger row movement is proposed.

I did not build this unit. I spawned no agents, changed no source, and created no commit, push, PR or merge. T0; off-cliff; report-only. THE LAWS bind. Read the assigned brief, Card, local door/adapter, THE_HANDOFF §2–§3, and relevant TESTING_DOCTRINE §§1–6. No vault, founder/sealed private lanes, sheets, DOSSIER, answers or .env content was opened. Only worker 4634 and its named container were operated on.

## Source identity and pins

Assigned review worktree: `~/.codex/worktrees/percard-sort-door/Libration AI Platform`.

Actual `git -C <worktree> log -2 --format='%H %P'` output:
```
989a8d42200cc3b1040eb1fb8b4f7481ca2c82b9 95ee7a731b523ee256d4cee7a47c127062472c0d
95ee7a731b523ee256d4cee7a47c127062472c0d ac26388c7d8173a6d0942dbbfb351a58ace913b3
```
Base: `ac26388c7d8173a6d0942dbbfb351a58ace913b3`.
Red witness: `95ee7a731b523ee256d4cee7a47c127062472c0d`.
Cure / reviewed tip: `989a8d42200cc3b1040eb1fb8b4f7481ca2c82b9`.

Pin command excerpts (`rg CARD_SHA256 3_Engineering.md`, `shasum -a 256 1_Vision.md`, absolute paths used):
```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/percard-sort-door/Libration AI Platform/1_Vision.md
```

Actual SHA256 over `git show <revision>:packages/spine/tests/test_worker_seams.py` bytes:
```
ac26388c7d8173a6d0942dbbfb351a58ace913b3 90cec5e61440bbd0c24fe2a21df4cb6edb9c0dc63172bc31f4b48cc60f266c66
95ee7a731b523ee256d4cee7a47c127062472c0d 3b69ed73d9d6bc74383d491cfcc6c6dda0273c023821b64beb7733445249d66b
989a8d42200cc3b1040eb1fb8b4f7481ca2c82b9 ca36537b173657a379cf864a6433863092c5e0daf39cb5eb9acf5abd571f346c
```

## Independent review findings

Both fixture classes register `cls.addClassCleanup(db_util.stop_db)` immediately before `db_util.start_db()`. This covers a startup exception as well as a later setup exception or normal completion. `ProcessEntryAnchors` subsequently registers its two temporary-directory cleanups and its connection close. Python unittest's inspected `doClassCleanups` uses `.pop()`: the connection therefore closes first, then the directory callbacks, then database removal. The per-test subprocess/file cleanup in `StandingWorkerReconnects` finishes before the class cleanup. No product or db_util implementation changes.

The new regression executes each actual `setUpClass.__func__` bound to a new direct `unittest.TestCase` subclass. Inspection of the installed unittest implementation confirms `TestCase.__init_subclass__` gives each new subclass a fresh `_class_cleanups = []`; the probes neither inherit nor mutate either real fixture's cleanup stack. All temporary patches remain active while the small suite runs its class cleanup and are restored afterward. The event equality checks stop exactly once at the end, and close before stop after acquisition. The five subcases split as three ProcessEntryAnchors cases (completion, start failure, campus failure) and two StandingWorkerReconnects cases (completion, start failure).

The red commit adds only this regression; after removing its new class from the parsed AST, the entire red module is AST-identical to the base. The cure adds just the two registrations. All old test methods remain structurally identical, and all test methods (including the new witness) are identical from red commit to cure. The whole module ran unchanged.

Actual AST comparison output (AST dumps exclude source locations):
```
UTC: 2026-09-27T22:01:57.011414+00:00
Python: 3.14.3 (main, Feb  3 2026, 15:32:20) [Clang 17.0.0 (clang-1700.6.3.2)]
Test methods: base= 18  red= 19  tip= 19
Existing methods removed: []
Existing methods structurally changed: []
Added: ['DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure']
All test method ASTs red-to-tip identical: True
Red minus new class AST equals base: True
```
Counts are class-level `FunctionDef` names starting `test_` in this module, compared by `ClassName.methodName`: 18 retained + 1 new = 19. Independently, unittest itself reports 19 in the full run below.

Actual `git diff --numstat <base> <tip>`:
```
63	0	packages/spine/tests/test_worker_seams.py
```
The red commit adds 61 lines; the cure adds 2 lines. `git diff --name-only <base> <tip>` prints this one path only. No sealed path, product, canon, gate, map or ledger changes.

## Independently driven red and green

Used clean `git -C <worktree> switch --detach <existing-revision>` for each revision, returning to the assigned tip before the green and full-module runs. The first sandboxed switch could not create its index.lock (exit 128); the narrow authorized escalation succeeded. Both switches succeeded under escalation, and the final tree is clean. No source rewrite or additional test was created.

At the red commit:
```
SPINE_TEST_WORKER=4634 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup -v
```
Executed from the assigned worktree. Exit 1; all five subcases fail specifically because the final stop event is missing. Exact independently captured output:
```
test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure)
F1-F4: a fixture must release its database even when setup raises, ... 
  test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='ProcessEntryAnchors', phase='complete')
F1-F4: a fixture must release its database even when setup raises, ... FAIL
  test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='ProcessEntryAnchors', phase='start')
F1-F4: a fixture must release its database even when setup raises, ... FAIL
  test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='ProcessEntryAnchors', phase='campus')
F1-F4: a fixture must release its database even when setup raises, ... FAIL
  test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='StandingWorkerReconnects', phase='complete')
F1-F4: a fixture must release its database even when setup raises, ... FAIL
  test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='StandingWorkerReconnects', phase='start')
F1-F4: a fixture must release its database even when setup raises, ... FAIL

======================================================================
FAIL: test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='ProcessEntryAnchors', phase='complete')
F1-F4: a fixture must release its database even when setup raises,
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
    self.assertEqual(events, expected + ["stop"])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['start', 'connect', 'campus', 'test', 'close'] != ['start', 'connect', 'campus', 'test', 'close', 'stop']

Second list contains 1 additional elements.
First extra element 5:
'stop'

- ['start', 'connect', 'campus', 'test', 'close']
+ ['start', 'connect', 'campus', 'test', 'close', 'stop']
?                                               ++++++++


======================================================================
FAIL: test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='ProcessEntryAnchors', phase='start')
F1-F4: a fixture must release its database even when setup raises,
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
    self.assertEqual(events, expected + ["stop"])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['start'] != ['start', 'stop']

Second list contains 1 additional elements.
First extra element 1:
'stop'

- ['start']
+ ['start', 'stop']

======================================================================
FAIL: test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='ProcessEntryAnchors', phase='campus')
F1-F4: a fixture must release its database even when setup raises,
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
    self.assertEqual(events, expected + ["stop"])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['start', 'connect', 'campus', 'close'] != ['start', 'connect', 'campus', 'close', 'stop']

Second list contains 1 additional elements.
First extra element 4:
'stop'

- ['start', 'connect', 'campus', 'close']
+ ['start', 'connect', 'campus', 'close', 'stop']
?                                       ++++++++


======================================================================
FAIL: test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='StandingWorkerReconnects', phase='complete')
F1-F4: a fixture must release its database even when setup raises,
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
    self.assertEqual(events, expected + ["stop"])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['start', 'test'] != ['start', 'test', 'stop']

Second list contains 1 additional elements.
First extra element 2:
'stop'

- ['start', 'test']
+ ['start', 'test', 'stop']
?                 ++++++++


======================================================================
FAIL: test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure) (fixture='StandingWorkerReconnects', phase='start')
F1-F4: a fixture must release its database even when setup raises,
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
    self.assertEqual(events, expected + ["stop"])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['start'] != ['start', 'stop']

Second list contains 1 additional elements.
First extra element 1:
'stop'

- ['start']
+ ['start', 'stop']

----------------------------------------------------------------------
Ran 1 test in 0.003s

FAILED (failures=5)
```

At the source tip, the same existing witness command: exit 0. Exact output:
```
test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure)
F1-F4: a fixture must release its database even when setup raises, ... ok

----------------------------------------------------------------------
Ran 1 test in 0.002s

OK
```

At the source tip, full unchanged module:
```
SPINE_TEST_WORKER=4634 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_worker_seams -v
```
Executed with authorized Docker access, only worker 4634. Exit 0 was observed before the container measurement. Exact output:
```
test_UNSET_is_unconfigured_and_NAMES_the_variable (packages.spine.tests.test_worker_seams.AssembleSigner.test_UNSET_is_unconfigured_and_NAMES_the_variable) ... ok
test_a_BROKEN_authority_refuses_BEFORE_any_connection (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_BROKEN_authority_refuses_BEFORE_any_connection) ... ok
test_a_LOCAL_TSA_signs_a_token_its_own_CA_verifies (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_LOCAL_TSA_signs_a_token_its_own_CA_verifies) ... ok
test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot) ... ok
test_a_NAMED_directory_without_tsa_cnf_REFUSES_the_boot (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_NAMED_directory_without_tsa_cnf_REFUSES_the_boot) ... ok
test_a_REPLY_verifies_against_ITS_OWN_query_only (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_REPLY_verifies_against_ITS_OWN_query_only) ... ok
test_the_PIN_is_read_at_boot_and_REFUSES_what_it_does_not_verify (packages.spine.tests.test_worker_seams.AssembleSigner.test_the_PIN_is_read_at_boot_and_REFUSES_what_it_does_not_verify)
Door 4470 A5: `SPINE_TSA_CA` that was not a certificate, or was ... ok
test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure)
F1-F4: a fixture must release its database even when setup raises, ... ok
test_ANOTHER_ca_alone_after_boot_is_NOT_trusted_the_PIN_is (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_ANOTHER_ca_alone_after_boot_is_NOT_trusted_the_PIN_is)
~~"another CA after boot stores NOTHING until restored"~~ — true ... ok
test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored) ... ok
test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored)
Door 4465 A2: a signer and its OWN `ca.crt`, swapped in ... ok
test_card_1_ANCHORED_card_2_REFUSED_card_1_STAYS_COUNTED (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_card_1_ANCHORED_card_2_REFUSED_card_1_STAYS_COUNTED)
F3, F5, F10 (door 4465 A1, the mid-loop case): one beat, two ... ok
test_the_BOOT_says_WHICH_authority_is_PINNED (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_the_BOOT_says_WHICH_authority_is_PINNED)
Door 4470 A5: the pin, said aloud in these lines exactly — on a ... understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 1, "quarantined": 0, "anchored": 0, "anchoring": "unconfigured"}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 0, "quarantined": 0, "anchored": 1, "anchoring": "on"}, "terminal": {"resolved": 0, "returned": 0, "held": []}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 0, "quarantined": 0, "anchored": 0, "anchoring": "on"}, "terminal": {"resolved": 0, "returned": 0, "held": []}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
ok
test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not) ... understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 1, "quarantined": 0, "anchored": 0, "anchoring": "unconfigured"}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 0, "quarantined": 0, "anchored": 1, "anchoring": "on"}, "terminal": {"resolved": 0, "returned": 0, "held": []}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
ok
test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT) ... ok
test_a_NEGATIVE_interval_is_REFUSED_at_the_command_line (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_NEGATIVE_interval_is_REFUSED_at_the_command_line) ... ok
test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS) ... ok
test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN) ... ok
test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS) ... ok

----------------------------------------------------------------------
Ran 19 tests in 101.925s

OK
```

## Container absence and remaining checks

The full-module process returned exit 0, then the clock command returned `2026-09-27T22:03:04Z`. After that completion, before any manual removal, ran with authorized Docker access:
```
docker ps -a --filter name='^/spine-intake-test-pg-4634$' --format '{{.Names}} {{.Status}}'
```
Exit 0, empty output: the assigned container was absent among running and stopped containers. No manual cleanup was performed.

Commands from the assigned worktree (absolute script and git paths used):
```
PYTHONDONTWRITEBYTECODE=1 python3 <worktree>/tools/archmap.py --check
PYTHONDONTWRITEBYTECODE=1 python3 <worktree>/evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head 989a8d42200cc3b1040eb1fb8b4f7481ca2c82b9
git -C <worktree> diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3 989a8d42200cc3b1040eb1fb8b4f7481ca2c82b9
```
Success-dependent commands were joined with `&&`; combined exit 0. Actual output:
```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
check_landing: base ac26388c7d81  head 989a8d42200c  2 commit(s)  1 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · 989a8d4 declares: unattended · rulings 89/99/100; maker preparation, checker and landing
  · 95ee7a7 declares: unattended · rulings 89/99/100; maker preparation, checker and landing
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 63 added line(s) in 1 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```
`diff --check` emitted nothing. Final `git -C <worktree> rev-parse HEAD`:
```
989a8d42200cc3b1040eb1fb8b4f7481ca2c82b9
```
Final `git -C <worktree> status --short`: empty, exit 0.

## Could not verify / limits carried forward

The regression verifies callback execution and order on **simulated** startup and later setup failures. It does not measure a real Docker migration/startup failure. The full-module run measures real normal completion and final container absence. Existing `stop_db` ignores Docker's command exit status; this cure does not fix Docker daemon failure, forced process termination, or SIGKILL. No independent volume-inventory measurement is claimed. No broader oracle or CI run was performed; CI remains later. This bounded SAFE is not a full security review, capability completion or permission to bypass the landing ceremony.

Observed unittest runtimes: red witness 0.003 s, green witness 0.002 s, full module 101.925 s. Cost and token metadata were not exposed: unmeasured, not zero. Clock checkpoints above were measured; exact review-start time and total end-to-end wall time were not measured.

Explicit stop: this independent review is complete. No further work is armed here; the next integration/landing decision belongs to the coordinating hand within its authorization.

Report completion UTC: 2026-09-27T22:04:47.743708+00:00
