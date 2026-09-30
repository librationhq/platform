*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 9 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Worker seams cleanup — maker 4633

Status: preparation; independent checker and landing remain the parent’s responsibility.

Start recorded UTC: 2026-09-27T21:53:13.344459+00:00
Worktree: ~/.codex/worktrees/platform-landing/Libration AI Platform
Verified initial clean HEAD: ac26388c7d8173a6d0942dbbfb351a58ace913b3 (git status --short produced no output).
T0; off-cliff; internal test-resource lifecycle. Only test_worker_seams.py is source ownership, ARCHITECTURE_MAP.md only if the generator requires it. Worker 4633 only. No production behavior changes, ledger edits, test deletions, broad security work, push, PR or merge.

Pins, actual command output:
```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/platform-landing/Libration AI Platform/1_Vision.md
```
Read Card; handoff walls and doctrine; testing doctrine including dated appends; Codex adapter; module and db_util. No nested AGENTS.md/CLAUDE.md found under packages. THE LAWS bind; maker never checker; no claim of independent verification.

## Before source editing — root cause, failure modes and witness

ProcessEntryAnchors.setUpClass starts its database, creates two local test authority directories, opens a connection and registers conn.close, then builds a fictional campus. StandingWorkerReconnects.setUpClass only starts its database. Neither registers stop_db. start_db itself removes this worker’s previous container, so the second class incidentally clears the first class’s leak, while the second class leaves its container at normal module completion. Readiness/migration failure after docker run can also leave a container while setUpClass raises. Unittest class cleanups run even if setUpClass fails; tearDownClass does not. Class cleanups execute last-in-first-out.

Prewritten failure modes:
- F1: normal completion leaves either class’s own database allocated.
- F2: start_db allocates its container then raises; registration after start would leak it.
- F3: ProcessEntryAnchors fails after connection acquisition (campus setup), leaving database allocated or closing the connection too late.
- F4: cleanup destroys the database before existing connection cleanup completes.

Intended single regression witness: run each real fixture setUpClass under a small real unittest suite with deterministic test-resource substitutes, recording acquisition/test/close/stop events. Cover normal completion and a startup failure in both classes, plus a post-connection campus setup failure for ProcessEntryAnchors. Assert the expected unittest result and exact event order, including one final database stop, and connection close before stop whenever acquired. This directly exercises class cleanup on ordinary and exceptional unittest paths without new network, authority, or product tests. It must fail before the cleanup cure and pass after. The existing whole module then supplies the live-container completion measurement.

Cure planned: add cls.addClassCleanup(db_util.stop_db) immediately BEFORE db_util.start_db in each database-owning class. Because it is registered first, existing conn.close and temporary-directory class cleanups run first; per-test process cleanup finishes before class cleanup. No db_util change.

Orientation limitation: an initial absolute-path session.py status invocation omitted workdir and measured the original checkout cc207fd5; it is NOT evidence of this worktree. The explicit git -C head/status above is the verified source basis. No state write was performed.

Observed token/cost metadata: unavailable, unmeasured. No estimate.

## Red witness — 2026-09-27T21:54:36.150462+00:00

Command (workdir assigned managed worktree):
```
SPINE_TEST_WORKER=4633 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup -v
```
Exit 1. The original fixture setup bytes are unchanged. One regression test, five subcases; all five fail specifically on missing final stop. Exact output:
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
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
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
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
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
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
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
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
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
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_worker_seams.py", line 838, in test_each_database_fixture_releases_on_completion_and_setup_failure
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

## Green witness / full-module run started — 2026-09-27T21:55:32.003474+00:00

Same witness command, exit 0 after adding cleanup BEFORE start in both classes. Red-first witness committed separately (95ee7a73; full sha follows). Exact green output:
```
test_each_database_fixture_releases_on_completion_and_setup_failure (packages.spine.tests.test_worker_seams.DatabaseFixtureCleanup.test_each_database_fixture_releases_on_completion_and_setup_failure)
F1-F4: a fixture must release its database even when setup raises, ... ok

----------------------------------------------------------------------
Ran 1 test in 0.002s

OK
```

Whole module command now running with escalated Docker access, only worker 4633:
```
SPINE_TEST_WORKER=4633 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_worker_seams -v
```
Log: worker-seams-cleanup-4633-module.log beside this report. Initial sandboxed docker status probe failed with permission denied at the local socket; the module was launched with the authorized narrow escalation, not claimed green yet. Python 3.14.3; /opt/homebrew/bin/openssl; OpenSSL 3.6.3. `tools/archmap.py --check` returned 0 with `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; no map edit needed. `git diff --check` returned 0 with no output.

## Whole module complete and source committed — 2026-09-27T21:58:14.843445+00:00

The module command above exited 0. Exact captured output:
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
Ran 19 tests in 104.766s

OK
```

Container measurement, AFTER successful module completion and BEFORE source commit, under authorized Docker escalation:
```
docker ps -a --filter name='^/spine-intake-test-pg-4633$' --format '{{.Names}} {{.Status}}'
```
Exit 0; output empty. This includes running and stopped containers; the assigned container was absent. No manual removal was needed. Only this worker identity was targeted by test db_util/start/stop operations. An earlier sandboxed status probe could not connect to Docker; no test failure was attributed to that probe and no code change was made for it.

Cleanup order: each test’s cleanup reaps its worker subprocess and closes its own files/connections before unittest finishes the class. ProcessEntryAnchors class cleanup is LIFO: class connection close, the second test-authority directory removal, the first test-authority directory removal, then stop_db. StandingWorkerReconnects has stop_db as its class cleanup. Because database cleanup is registered before start_db, unittest invokes it after setup raises as well. The witness uses real unittest class lifecycle and substitutes only fixture resource operations; existing product tests ran unmodified in the whole-module test.

Preservation check: AST comparison against the verified base printed `All 18 existing test methods remain AST-identical; added 1 regression test.` Whole module = 18 retained + 1 new = 19 tests. One new witness has five subcases (three ProcessEntryAnchors, two StandingWorkerReconnects). No production source or db_util.py edit. No map regeneration required.

## Committed identity and scope

Branch: `codex/worker-seams-cleanup`
Source head: `989a8d42200cc3b1040eb1fb8b4f7481ca2c82b9`
Source parent (red-first witness): `95ee7a731b523ee256d4cee7a47c127062472c0d`
Witness parent / verified base: `ac26388c7d8173a6d0942dbbfb351a58ace913b3`

Exact `git diff --numstat ac26388c7d8173a6d0942dbbfb351a58ace913b3 HEAD`:
```
63	0	packages/spine/tests/test_worker_seams.py
```
Exact `git status --short`: empty (clean).
Full commit and parent identity/trailers (`git log -2 --format=...`):
```
989a8d42200cc3b1040eb1fb8b4f7481ca2c82b9 95ee7a731b523ee256d4cee7a47c127062472c0d
test: release worker seam databases after class fixtures

Register each database-owning class cleanup before startup, so normal
completion and startup or later setup failures release the assigned
container. The preexisting connection cleanup runs first in LIFO order.
The red-first regression witness covers both fixture classes; all existing
assertions remain unchanged. Independent review and landing are pending.

Landing-Basis: unattended · rulings 89/99/100; maker preparation, checker and landing pending
Codex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094
Co-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>

95ee7a731b523ee256d4cee7a47c127062472c0d ac26388c7d8173a6d0942dbbfb351a58ace913b3
test: witness worker seam database fixture leaks

Exercise both fixture setup methods through unittest class lifecycle on
completion and setup failure. The new witness fails on missing cleanup
against ac26388c7d8173a6d0942dbbfb351a58ace913b3; cure follows separately.
No existing tests or assertions are removed. Independent review is pending.

Landing-Basis: unattended · rulings 89/99/100; maker preparation, checker and landing pending
Codex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094
Co-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>

```

## Post-source-commit validation

Commands, workdir assigned managed worktree:
```
PYTHONDONTWRITEBYTECODE=1 python3 ~/.codex/worktrees/platform-landing/Libration\ AI\ Platform/tools/archmap.py --check
PYTHONDONTWRITEBYTECODE=1 python3 ~/.codex/worktrees/platform-landing/Libration\ AI\ Platform/evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD
```
Both exited 0. Archmap exact output:
```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```
Landing check exact output:
```
check_landing: base ac26388c7d81  head HEAD  2 commit(s)  1 path(s)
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
`git diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3 HEAD` exited 0 with empty output.

## Limitations, disclosure, stop

This is a maker report, not independent verification. No full campaign oracle or CI run is claimed; the relevant whole module and specified local checks are the measured validation. No product capability or ledger state moves. No push, PR, merge, protected-branch operation or worktree removal. Both commits must accompany integration to preserve the red-first history.

The regression verifies callback execution and order on simulated startup and later setup failures, not a real Docker migration failure. The successful whole-module run verifies real removal on ordinary completion. stop_db still ignores Docker command status, as existing db_util.py does; callback registration does not cure Docker daemon failure, forced process termination, or SIGKILL. Those are outside this narrow cleanup.

Observed cost and token metadata remain unavailable/unmeasured. Wall-clock from unittest: witness red 0.003 s; witness green 0.002 s; whole module 104.766 s. Tool-call/orientation time is not part of those test runtimes. Source remains in its managed worktree on its clean assigned branch.

Explicit stop: maker implementation and requested validation complete. Next act belongs to the orchestrator: independent checker on the committed diff, then the separately authorized integration/landing process. Nothing here represents checker approval or a landing.

Report completion UTC: 2026-09-27T21:58:14.878030+00:00
