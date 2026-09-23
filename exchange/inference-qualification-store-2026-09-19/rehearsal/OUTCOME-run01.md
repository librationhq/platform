# Independent saved-outcome audit — qualification store run01

Reviewer: `/root/qualification_store_source_review`, 2026-09-19. T0/off-cliff
saved-evidence audit. I made none of the store implementation, tests or launcher.
I previously reviewed their source and finite readiness. For this task I read
the actual saved test transcript, blocker output, parent/child JSON, enabling
diff and selected file evidence. I reran no target, imported no target and used
no SQL, Docker, database, provider, network or Git operation. The only executed
instrument was a standard-library reader checking JSON, hashes and source text.

**PASS — ten tested fictional durable-store mechanisms, within the recorded
finite scope.** The saved evidence supports the result. No new failure or
unresolved discrepancy was found that warrants a rerun. This is not a full
oracle, production qualification, complete-Q5, landing or activation verdict.

## Exact execution and result binding

| Artifact | SHA-256 |
| --- | --- |
| `run_db-enabled.py` | `486332a94f43d7c3749404e71e48db39d9b51f185dc05309360fb0cb7ed2d391` |
| `SELECTION-enabled.json` | `4f14a50c9e6ce9626c9508d201f9919cbd8e73acbe2e008735bed3c5f37d7a5d` |
| `run01/parent-results.json` | `8f7bd7ef48427c2e363aaed1e83f295a82e27cefe60a586968f3793ef1176266` |
| `run01/child-results.json` | `80e6a1bae6e6fd68af09791b619a746732f4b3255c74e04872527bc317229117` |
| `run01/tests.txt` | `c4a5f1fb9b595f70b79506b1a94f3581d033aee213657d7cfb66ea4f140bb932` |
| `run01/child-terminal.txt` | `030c42aba3c501454cc0fcc12fd05b95c2932bb9637ba7254c5897ad291892b7` |

The enabled runner differs from the reviewed draft only in selection filename
and selection SHA constant. The enabled selection differs only by enabling
execution, clearing unmet prerequisites and binding the two completed reviews:
`SOURCE-REVIEW-v2.md` (`e2aad16a…`) and `rehearsal/READINESS.md` (`d85f9859…`).
I compared those deltas directly and rehashed both review files. The engine,
schema, test source and subject selection did not change in the enabling act.

Selected implementation remains schema `8a388cfe…`, helper `2895b70b…`, fixture
`574bbb31…`, test successor `9449eb3d…`, and PREPARATION-v2 `27850d96…`.
Full hashes are in the exact review and manifests linked by this execution.

## What ran and what it established

The actual transcript names all ten selected methods, each `ok`, followed by:

```text
Ran 10 tests in 3.996s

OK
```

Child JSON records ten tests, zero failures/errors/skips/expected failures/
unexpected successes. Its exact identity list matches the enabled selection.
The child elapsed time was 5.163 seconds; parent elapsed time was 25.201 seconds.
These are this finite run's durations, not a platform performance benchmark.

The successful assertions establish, for the selected real PostgreSQL fixture:

- Missing current state and explicit production entry points refuse; the
  fictional publication/current-read path retains exact candidate, signature
  envelope and verifier-reference bytes without treating them as verified.
- Withdrawal and republishing the same signed candidate generation advance
  authorization epochs and preserve transition history. Configuration
  replacement advances its independent epoch. Stale epochs, history mutation,
  truncation and orphan transitions refuse.
- The repaired shape-valid reset actually reaches the epoch/transition guard:
  its test enters real source admission and requires the guard's exact primary
  error message. Missing admission or a shape CHECK cannot satisfy that test.
- The declared ordinary SQL reader/issuer/other/router identities have no
  superuser or BYPASSRLS status or membership; RLS ownership/grant refusals,
  issuer scope, tenant mismatch and typed-owner entry are exercised alongside
  useful positive issuer/reader controls.
- Actual route INSERTs preserve exact-step/wildcard, rank and authority
  selection rules, invalidate mismatching current configuration, and coexist
  with the original immutable routing guard. Both route/read lock orders and
  both read/withdrawal commit orders are exercised.
- A busy qualification head causes NOWAIT to unwind the complete owned unit;
  a separate connection reacquires source admission. Expiry is checked after
  an actual source-fence wait, and future not-before values refuse.
- Actual INSERT and deferred-commit faults roll back the attempted publication.
  Separate coherent current-row fixtures with malformed manifest and envelope
  bytes reach the actual current-reader parsers and require their exact bounded
  refusal messages. Prior valid records remain unchanged. The earlier
  activation-parser and canonical-but-wrong-binding regressions also pass.

These conclusions follow from the frozen test source and successful actual
methods together, not from counting generic `ok` lines alone. The malformed
fixtures use direct SQL under the deliberately granted fictional issuer; they
are robustness controls, never a signature qualification claim.

Four `QUALIFICATION_BLOCKED` observations appear in the child terminal. Their
waiter/blocker PID pairs and queries are: 1071/1067 source admission, 1072/1068
source admission, 1078/1074 actual routing INSERT, and 1089/1086 source admission.
The tests obtained these through `pg_blocking_pids` and a Lock wait event. The
first two concern read/withdrawal ordering, the routing INSERT concerns the
global revision, and the final wait concerns expiry after source admission.
The NOWAIT branches are error assertions rather than extra observed waits;
these different instruments are not conflated.

## Runtime, scope and cleanup evidence

The parent applied exactly the 134 selected SQL inputs in order. I matched its
absolute-path/hash application list to the preparation and rehashed those
files. All 134 saved `psql` commands returned zero. Three initial pg_isready
probes reported no response, followed by accepting connections; those ordinary
startup probes are not failed schema applications.

The saved image inspection identifies the exact selected Linux ARM image
`sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`.
The unique owned container ID was
`b043b99d6d84b8b9f99f923cc583b7ddc8efa0329630e06614b06ac0fc3ac899`,
with owner label `3ca316873475422086e586fe151e25cb` and only the recorded
`127.0.0.1:9874` database mapping. The saved commands show the ownership checks,
successful removal of that exact ID, and empty final exact-name listing.
Parent records child exit zero, child reaped and owned container absent. This is
a verification of saved cleanup evidence, not a new Docker query by this audit.

All thirteen selected module origins match their exact source paths/digests.
The child records 393 module-origin entries and 354 distinct observed runtime
files; I rehashed all 354 files without importing them. Fourteen qualified
native images were observed before subject import and fifteen after tests,
including the actual selected Pydantic core. I verified the recorded native
file hashes. The two cache-backed macOS SSL images have path/host identity
evidence, not invented standalone file hashes. Public default-CA observations
agree before import, after import and at finalization; they confer no TLS
qualification.

The actual five forbidden-function inventory matches the reviewed router,
provider factory, stream and run-persistence entries. No forbidden call or
Python audit refusal was recorded. The trace guard remained installed through
cleanup, profile state was restored, no new live threads remained, host identity
was revalidated and all startup/module/runtime/input drift lists are empty.
Both recorded cache-creation flags are false; the two named cache paths also
remain absent at this read. Python-level guards are not a universal native
network sandbox: the reviewed test DSNs and source constrain intentional
native libpq connections to the owned fixture.

## Qualification boundary and explicit stop

This run qualifies the tested **fictional mechanics**: immutable storage,
monotone current heads/history, scoped ordinary-role access, actual route-write
serialization, complete-owner NOWAIT behavior, post-wait time checks and corrupt
stored-byte refusal. Constructing or retaining the returned fictional descriptor
does not grant a dispatch capability.

Production issuer/verifier/current-use entry points remain explicitly
unimplemented and refusing. Signature/quality adjudication, served-model
guarantees, actual attempt and request-generation admission, health ownership
and atomic settlement, accepted run/dependent use, late safety consumers,
metering/queue integration, real-data activation and the full platform remain
owed. No campaign package is advanced by this result. Explicit stop: return
this report to the root; no broader check or rerun is requested by this audit.
