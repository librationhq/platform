# Actual diagnostic run outcome review

2026-09-19 · `dispatch_db_runner` · T0/off-cliff saved-evidence audit. **PASS for the two selected diagnostic schedules and their existing logger boundary.** This is not full-beat, general privacy, landing or platform acceptance.

I did not author these diagnostic tests/fixture, their launcher, the logger or the exercised beat handlers. I authored the older reused lifecycle, shared module-selection and earlier machine-journey preparation. This audit therefore discloses that infrastructure contribution and relies on the separate nonmaker exact instrument readiness review (`2f4ae80add042ff11432d5f9be3669766650f3dc2f678fcfd24784313fa8f7ca`), rather than self-approving the shared lifecycle. I read the complete current launcher, test and fixture, the source/readiness reviews, actual beat/logger bodies, and saved outcomes. No target import, rerun, live Docker/SQL query, dependency change, Git or product edit occurred.

## Identity and recorded outcome

| Saved artifact | SHA-256 |
|---|---|
| `run01/parent-results.json` | `f9b8629e738bc989d18fd242d4a36e83fbfdacd64c4deabd7a30f4da22e5811b` |
| `run01/child-results.json` | `795d645c9595c1a6b7a1d3c9cfd1650bf55d383ced6cde8f8e92e79ca7dad7de` |
| `run01/tests.txt` | `4053763fe0250ba5b1d5c26fec9f6e18e286155e6699ab767159efde9bbcf264` |
| `run01/child-terminal.txt` (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The recorded launcher `1b1b82e4c645bd9b09dc73cb2cde5d40156d9d7dbaa39aa819f15e6066ebe809` and selection `d28b94dbfaaeaedc2bfb0bdc701094ad3d2700441ef43aa65ddeb2621bb6b52d` match the independently reviewed files and current bytes. Parent and child both record passed; child exit is zero; the transcript records **two tests in 0.167 seconds**, child 1.221 seconds and parent 19.920 seconds. Root reports that tool session 15793 completed with exit zero; this audit independently checks the persisted records, not that tool session itself.

Exactly these two methods ran, with zero failures, errors, skips, expected failures or unexpected successes:

- `BeatDiagnosticContracts.test_real_pending_refusal_stops_later_organs_marks_alive_and_logs_fixed_statuses`
- `BeatDiagnosticContracts.test_real_liveness_refusal_logs_failure_then_recovers_without_running_any_organ`

Both use the `beat_diagnostic_contracts` alias. Their AST inventory and undecorated method identities match selection and child records. No prepared-but-unrun method is counted.

## What the pass establishes

The first method's bound assertions establish a real ordinary-role `_pending_cards` SELECT failure: exact P0001/RaiseException plus distinct fictional primary message/detail. The Cursor subclass calls genuine `super().execute`, records the actual error, then sets existing shutdown and bare-reraises; that flag mutation is explicit scheduling instrumentation. The actual beat handler records the failure, later organs stop, and actual `_mark_beat` advances the stored timestamp. Complete card/report snapshots and seven work-table counts remain unchanged.

The second method starts stopped. The genuine last-beat UPDATE receives its separately scoped SQL refusal, reaches the actual mark catch, and leaves the timestamp unchanged. Changing only application_name disables that fixture fault. An all-stopped retry advances the stored timestamp, produces no second SQL error and changes no work state. This is liveness recording under these schedules, not successful card processing or general health.

Each real logger call is checked through an actual logging.Handler: exact fixed JSON schema and statuses, no message/detail sentinels or fixture identifiers in LogRecord arguments or formatted output, no exc_info, and raw-result equality plus errors/stopped-list identity preserved. The raw returned errors intentionally still contain SQL details. This pass qualifies that logger sink; it does not qualify arbitrary consumers of raw beat results or cure their disclosure risk.

Fixture checks executed under the ordinary spine_app role require FORCE RLS, nonownership, no superuser/BYPASSRLS membership, positive own-tenant visibility, negative foreign-tenant visibility and the exact restrictive policy/function permission. No policy/guard is disabled. The default-deny product profile admits only the exact beat/queue/mark/tenant-read or logger helpers and their nested code. A forbidden entry raises BaseException before its body and cannot be swallowed by ordinary organ catches. The tests also restore shutdown/profile/logger state and register connection cleanup. They do not execute another organ, provider, fold, checkpoint, main or loop.

The saved artifacts retain unittest outcomes rather than a separate raw SQL-error/snapshot/log transcript. The detailed behavior above follows from the passing exact, rehashed assertions and executable guards, not from an independent post-run database query. No such query or rerun was performed.

## Bindings, runtime and cleanup

A stdlib-only audit reconstructed the exact 61-module map plus test and the **137 ordered SQL inputs**: base first 132, four reviewed overlay schemas and diagnostic fixture. Both composition digests and every selected import's observed origin match. All 137 recorded psql applications exited zero. I rehashed 732 explicit reference occurrences covering 517 distinct paths across finite source/schema/preparation/runtime bindings, plus every one of the **401 observed files** and the recorded file-backed origins among **436 modules**. No mismatch was found.

Runtime manifest `8160b38841ae8d1a591502d952d1e320e721cb686d1be9bd44473cc2bb10ac4a`, helper `4b7d6fafca559e64853066911f1dff4267b03678c73f659aa99658eae3395955`, interpreter `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e` and passed prerequisite parent `4f8eaad8cbb1900bf520e3d08cb64a3729a86ed8e8f297c3995196464605040e` remain exact. All 279 selected runtime files and seven wheels were rehashed. Native observations are the same 12 psycopg/libpq images before loading and those 12 plus the exact required Pydantic core afterward; every native digest matches. Parent/child scope matches, no product body is extracted, and startup/runtime/input drift lists are empty. Both cache flags are false; no interruption is recorded.

Saved Docker commands establish the selected cached image, `--pull=never`, unique owner/name, loopback **127.0.0.1:9852**, 1 GiB/2 CPU/256-PID limits and no host bind or privileged mode. The only nonzero commands are startup pg_isready polls: exits 2, 2 and 1 (no response, no response, rejecting), followed by exit 0 accepting before SQL. They are not failed schema/test commands.

The owned container is `4793cf7ecf5c9ffe9f05a70b46432d1a1ff52dde6b970f3b69ae20dfba723284`, owner label `e480a6a41f2f491b9b149fa574549279`. Saved inspection confirms the label and ID before removal; `rm -f -v` returns that exact ID with exit zero; final name-filtered listing is empty. The child was spawned and reaped, parent finalization cutoff is recorded, and all three output hashes match. This is saved cleanup evidence, not a new live-daemon assertion.

## Limits

No material mismatch was found in this finite outcome. The two passing methods supplement the preserved logger tests; they do not multiply them or establish complete heartbeat progress. Other organs, genuine provider/wire behavior, production roles, startup/stderr logging, raw-return privacy, publisher/fold/proof behavior, pending retention recovery/discharge, migration sequencing, founder authority and platform completion remain outside this result. Historical failures remain untouched.
