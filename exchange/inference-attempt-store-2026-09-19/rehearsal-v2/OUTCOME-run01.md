# Independent attempt-store run01 outcome audit

2026-09-19. Reviewer `/root/qualification_store_source_review`. T0/off-cliff,
saved-evidence audit only. I authored none of the tested source, tests or runner.
No target import, rerun, SQL, Docker, network, Git or implementation action was
performed. Earlier readiness and the first failed run remain unchanged.

**FAIL. All 139 SQL inputs applied; the child ran all eight selected methods and
reported four failed assertions and seven errors.** Three methods completed
successfully; five had failures/errors. The larger assertion/error count includes
subtests and is not eleven different tests. No skip, expected failure or unexpected
success was recorded. This run does not qualify the attempt-store packet.

| Saved artifact | SHA-256 |
| --- | --- |
| Enabled `run_db-enabled.py` | `a793d824afe52274fc0d1987af8945239f49c55382a35c2ffa7ad960b11d622a` |
| `SELECTION-enabled.json` | `d94893488c912fda0a4fadb7546addaa999bdfaf636ae04c8ca303db3e26ccc5` |
| `run01/parent-results.json` | `7496a0405740e5dd2e5ff728e392d65dae258eb952b508e3c1836ec793cbbfe9` |
| `run01/child-results.json` | `e1c913edc42a477db8473e75dc63e5b5235ab5b5db7c982a5656b767c3cb0dcd` |
| `run01/tests.txt` | `2ca376e34f42c05669e8225c69e8fb30282788f1bfbc8918fc6d090b12590fa9` |
| `run01/child-terminal.txt` | `0a3f15bd549ac3cfe3367b4f37ee335b8a3a5fb6780a6a9de00d6afbd0307d6e` |

The enabled runner differs from reviewed disabled `086256f7…` only in selector
filename/hash. The selector changes only the enable flag, clears the fulfilled
prerequisites and binds the exact two reviews: source-v4
`08b3d34eade06160f3327ae683f3849112dd61ea5c1fce27993b939544013384`
and rebound readiness
`43cec650c61c483f17b0aea162cef03e82fb1edc6aa8d2afd03ff6d44ebaecc4`.
Corrected test review-v2 and the preceding failure remain explicit additional
prerequisites. No inventory, guard, parent or timeout change occurred.

I read the complete saved test and terminal transcripts, parsed both complete
result files, checked the command/result records and compared the actual
source/test locations named in every traceback. All parent output hashes match
the saved files. The 139 successful application records match the exact selected
SQL order and hashes, including corrected schema-v4
`32af4f415f8a617682f67b26940d622a0572ce7324a743c6166267d04167fa2f`
at index 137 and fixture
`e66da03c7c92cce2046d036732038653708a5f7dbb5420b5516e01c78e895ed8`
at index 138. There are 139 successful `psql` command records. Thus the prior
foreign-key application defect was cleared in this actual run; successful DDL
did not establish correct function execution.

All 26 actual selected module origins match the selection, including helper-v2
`d15602b3d3c18e2777549055fd9451858db8598d051ef0df3a87d1eceead07c3`
and tests-v2
`f52915eed7acfe66b93e732d379305931d235129a6acd12ae23a9e100f10aefa`.
The selected eight IDs match exactly. I independently rehashed 387 structured
reference occurrences over 205 distinct paths across enabled selection and
preparation, all 367 observed runtime files and all 15 final native images;
none differed. The 406 recorded module origins include the actual binary
psycopg extension and Pydantic core rather than replacement implementations.

## What the tests actually establish

The complete passing methods are current-admission identity/dependencies/absence,
both withdrawal orders/global NOWAIT unwind, and ordinary roles/foreign
references/explicit production refusal. Their source assertions apply to the
actual ordinary fixture roles and selected PostgreSQL functions. These are
bounded successful observations, not a passing verdict for the failed suite.

Seven errors have the same concrete source cause. Each reaches the sampled
settlement branch and PostgreSQL reports `UndefinedTable`, with `missing
FROM-clause entry for table "settle_fictional_inference_attempt"`. The saved
query is `UPDATE spine.provider_health SET
outcomes=settle_fictional_inference_attempt.outcomes`. In the selected function,
`outcomes` is a local declaration in its body, but this SQL qualification does
not resolve that local variable. The database rejects the statement. The seven
occurrences are:

- Old observed failure in the real expiry/replacement method, line 484.
- Withdrawn historical cleanup's observed failure, line 557.
- Completed, valid model-decline and transport-error subtests at line 583.
- The later socket-error sample in the same closed-facts method, line 607.
- The INSERT-fault method's subsequent ordinary reconciliation retry, line 715.

This falsifies the claimed sampled-settlement behavior under this exact schema.
Earlier source review, including my source/test interaction review, did not
identify the executable SQL defect. No cure is approved by this outcome audit.

The half-open test fails at line 436 while observing its second waiter. Its
inherited `blocked` helper requires the admin backend PID itself in
`pg_blocking_pids(waiter)` and `wait_event_type='Lock'` within four seconds. The
saved terminal records the first waiter's direct admin blocker, but no qualifying
row for the second waiter. That proves the observation assertion failed. It
does **not** establish which backend or lock blocked the second waiter, whether
a queue chain explains it, or a defect in the one-probe implementation. The
saved evidence lacks that waiter's lock-chain details. Winner/loser and exact
retry assertions after this point were not reached.

The remaining three assertions occur before later subtest obligations: the
historical expired case receives `('probe','breaker_open')`, the superseded-pass
case `('breaker_open','breaker_open')`, and the terminal COMMIT-fault case
`'breaker_open'` where a probe was required. The test source supports a plausible
cascade: prior sampled settlement errors roll back before clearing the owned
probe, subtests share the current method's fixture, and `open_fixture` only
changes `opened_at` when `probing=false`. These observations are consistent with
that retained state, but do not prove that curing the SQL defect will make the
later assertions pass. They remain failed/unestablished until a reviewed run.

The real-lease method reached its sampled settlement after the actual database
120-second expiry check, old-positive refusal, replacement nonce assertions and
old-release preservation checks. Its final `ATTEMPT_REAL_LEASE` record was never
emitted, so there is no independently printed exact elapsed lease measurement
or completed favorable-sample/live-probe schedule. The terminal INSERT-fault
subtest reached its retry after checking PX991, no returned receipt, absence of
settlement, unchanged health and still-valid probe. The retry failed; the COMMIT
fault was not reached. The pretransport-deadline helper is later than the failed
socket sample, so its new controls were not exercised in this run. None of those
unfinished obligations may be reported as qualified.

The four actual `PASS_BLOCKED` rows are two source-admission waits, the
qualification-expiry provider-row wait and the first half-open provider-row wait.
They are real database observations, not evidence of the missing second waiter's
blocker or of completion of every intended race schedule.

## Independent execution and cleanup evidence

Test elapsed time was 133.078 seconds; child elapsed 134.404996 seconds and parent
155.326515 seconds. Both result files say `passed=false`. The child was spawned,
exited 1 and was reaped. No timeout/interruption is recorded. All twelve expected
forbidden code identities were installed; forbidden-call and audit-refusal lists
are empty, the guard remained intact through cleanup, profiles were restored,
and no new surviving thread was recorded. Startup, runtime and input drift are
empty; no cache was created. Actual macOS host identity was revalidated. The
three public-CA observations agree; they expressly do not claim TLS or directory
content qualification. These successful controls validate the bounded instrument
record despite the failed product/test result.

The saved container identity is
`7a1569e314020e5c6d15cd3de4cc4d933215d6be48c6a1026a594c0c2c5cb08e`,
with exact name `libration-source-fence-d036112346144ab0b499c5aabb310c20`
and owner label `d036112346144ab0b499c5aabb310c20`. Both saved inspections agree
on that ID/name/owner and cached PostgreSQL 18.6 ARM image
`sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`.
Creation used pull-never, 1 GiB, two CPUs, 256 PIDs and only loopback port 9876;
inspection shows no host bind mount. The first three readiness polls were not
ready and the fourth succeeded. After the tests, removal targeted that exact
verified ID with `rm -f -v`, returned zero, and the final exact-name listing was
empty. `owned_container_absent=true` agrees with that record. No live container
inspection was performed by this reviewer.

The next action requires separately reviewed, preserved source/test corrections
and an exact instrument rebind. This audit authorizes neither those corrections
nor execution, landing, provider qualification, production usage or broader
platform claims. Explicit stop after delivering the audit.
