# Retention schema rehearsal — independent outcome review

2026-09-19 · Reviewer: `dispatch_db_runner` · T0, off-cliff, report only.

**PASS for the six selected schema methods and their stated fictional PostgreSQL scope.** The saved results support the reported success without skips, drift or cleanup failure. This is neither product acceptance nor landing approval.

I made neither the schema, tests nor this launcher. I previously made the originating lifecycle driver; its separate independent review is identified in this rehearsal's `READINESS-REVIEW.md`. This audit independently read saved results and observations, checked their bindings and current file hashes, and made no target imports, reruns or live Docker calls. Root reports session `8627` consumed with exit 0; the saved parent independently records child exit 0 and successful reaping.

## Exact evidence

| Saved file in `run01/` | SHA-256 |
| --- | --- |
| `parent-results.json` | `f2ed7a7a609fa7b185209a1bc7998e9bf7f80f961ddf5ad9f4d14088f92a64e4` |
| `child-results.json` | `6996179058aac6788f18a51a60811e54c45efcce418cb554f95911bba1ff0563` |
| `tests.txt` | `67105d2f69abfc3677e429373337fca1e5c8c5f1534b46268f511778a13a0f49` |
| `child-terminal.txt` | `3598dc92f293c7e080c2f7da3b85b279ba082bc8fc5fdc1465639744a684589d` |

All four hashes match actual saved bytes, including the parent's three output bindings. Launcher `681bacfbc56ee55fee9fe506ebc95e370c6dd2d0472ca4a1f1672dce10b94d42` and selection `9c75dcdb4f7151f302f7067c97593b6041bb4b789f1f1008ece32b6e39ed5662` match the reviewed files. The preparation, schema, fixtures, source modules, exact reused parent/child spans, runtime and prior preflight bindings also match. A static recursive check rehashed 276 unique declared selection/preparation/runtime file bindings.

All 134 SQL inputs match preparation order and digests; all 134 `psql -X ... ON_ERROR_STOP=1` executions returned 0. The only nonzero command results were three initial `pg_isready` responses of 2 before readiness succeeded.

## Actual tests and schedules

Exactly these six methods of `retention_schema_contracts.RetentionSchemaContracts` passed:

- `test_capture_is_atomic_nullable_immutable_and_survives_raw_erasure`
- `test_pending_exact_publication_and_quarantine_have_distinct_durable_states`
- `test_ordinary_privileges_rls_and_coverage_cannot_self_enable`
- `test_coverage_invalidator_takes_actual_x_in_both_owner_orders`
- `test_same_transaction_insert_delete_identity_reuse_matrix`
- `test_committed_source_erasure_reuse_and_nonclaim_compatibility_controls`

The runner and test log agree: six tests, zero failures/errors/skips/expected failures/unexpected successes; test time 3.019 seconds, child 3.820 seconds, parent 26.762 seconds. Sequential assertions cover atomic capture/rollback, nullable association, metadata immutability and survival after raw deletion, distinct pending/published/quarantined states, ordinary privileges/RLS, coverage refusal and isolation controls.

The 44 terminal lines contain exactly 24 blocking observations and 20 result observations, not 44 tests. Independently checked complete, unique Cartesian populations:

- Eight coverage schedules: invalidator/reader first × commit/rollback × ordinary/forged admission marker. Actual owner PID occurs in each waiter's blocker list, with an ungranted transaction-ID ShareLock. Forged markers bypassed no lock. Invalidator rollback preserved coverage; invalidator commit removed it. Reader-first schedules ended uncovered after the waiting invalidator completed.
- Eight same-transaction identity-reuse schedules: insert/identity move × contender before/after raw deletion × source transaction commit/rollback. Each before-delete contender remained blocked after deletion with the same waiter and owner PIDs. Committed capture retained its witness and refused reuse; rolled-back capture left no witness and allowed replacement.
- Four already-committed-source schedules: insert/identity move × deletion commit/rollback. Every contender blocked, and none committed replacement. The passing frozen assertions distinguish retained-identity refusal after deletion commit from unique violation after deletion rollback, with final row checks.

## Runtime and disposal

All 291 observed file hashes still match. The 326 recorded module origins resolve to the selected runtime/stdlib and exactly the five selected source/test aliases plus the runtime helper. The same 12 bound native images appear before and after, including selected libpq; their hashes match the runtime manifest. No worker, ratifier, fold, provider or Pydantic module was imported. Parent/child report no input/runtime/startup drift, generated cache or interruption.

Saved Docker commands bind the cached image, explicit loopback port `127.0.0.1:9850`, unique owner label, nonprivileged container and resource limits. Both inspections identify container `47af86ad7aa252a38a940c14526829ff366a33a70e7ef9cd38144a548e29dfc7`; removal targets that exact ID with its volume, succeeds, and the subsequent exact-name lookup is empty. No host bind mounts were present. These are verified saved lifecycle observations, not a new live-daemon inspection.

## Limits retained

This qualifies the selected metadata schema and explicit fixture capabilities in these schedules. Direct SQL publication used fictional non-proof bytes and arbitrary card UUIDs; it establishes neither authenticated human action nor chain proof or a member journey. Fixture grants do not establish production least privilege. Actual producer/consumer integration, publication-versus-erasure interleavings, every multi-row reuse form, representative query plans/scaling, historical coverage qualification and operator recovery remain separate obligations. No retention purge/discharge authority, pending-recovery policy, activation, comprehensive oracle, platform completion or permission to land follows from this result. Prior failures and reviews remain unchanged.
