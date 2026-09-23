# Half-open contention observation correction

2026-09-19. T0/off-cliff static investigation only. No test/source/SQL changes or execution. This examines the saved failure and proposes a narrower truthful test observer; it is not a passing outcome or whole-store review.

**The test requires an unnecessarily direct blocking edge.** In `tests/test_attempt_store_v2.py:426–450`, the administrator holds the real `provider_health` row while two ordinary jobs, using distinct tenant source fences, call the actual health-admission function. Line436 invokes inherited `blocked(a, admin)` then `blocked(b, admin)`. The helper (`understanding-pass-basis-2026-09-19/tests/test_pass_basis.py:124–135`) accepts only when `pg_blocking_pids(waiter)` directly contains the administrator. Each call has a four-second observation cap.

The saved terminal records contender1111 blocked by administrator1101 on the actual health-admission query. The saved failure is at the second `blocked` call. No second-waiter activity/blocker row was saved. Thus the evidence establishes that the direct-owner prerequisite was not observed before timeout; it does **not** establish which alternative edge existed, a deadlock, or a production single-probe failure. A queue-mediated edge is a source/documentation-supported explanation, not a captured run fact.

PostgreSQL18 documents that `pg_blocking_pids` includes conflicting lock holders and conflicting waiters ahead in the queue. It does not promise that every ultimate row owner appears directly. Duplicate PIDs can occur, and zero denotes a prepared-transaction blocker. [Official PostgreSQL18 session-information documentation](https://www.postgresql.org/docs/18/functions-info.html#FUNCTIONS-INFO-SESSION).

## Narrow successor observer

Change this half-open method’s two observations to one bounded `blocked_contenders(a, b, admin)`; do not alter the inherited helper or unrelated single-waiter schedules. Keep the four-second total cap, existing polling interval, actual row lock, jobs, application names and their normal cleanup. On each poll, query **only these three backend PIDs in one SQL statement**, returning PID, application_name, backend_start, xact_start, state, wait_event_type, query prefix and `pg_blocking_pids(pid)`. This limits sampling skew; the function calls still inspect changing lock-manager state and must not be described as one atomic lock snapshot.

Accept a poll only if:

1. Three distinct expected sessions are present; the two job application names match the actual names assigned by `Job.run`, and their backend identities are unchanged. Both jobs are unfinished immediately before and after observing the rows.
2. Both contenders are active, `wait_event_type='Lock'`, executing the selected `SELECT h.* FROM spine.admit_fictional_attempt_health...` prefix (well within default activity-query capture). The administrator still owns the open transaction containing its successful `SELECT ... FOR UPDATE`; it has no blocker. No source-fence wait, unrelated statement, completed job or missing row substitutes for the intended contention.
3. Deduplicate each blocker list, then reject zero, outside PIDs and self-edges. The graph over these three PIDs must be acyclic, every contender must have nonempty blockers and a path to the held administrator, and all paths terminate there. Both direct edges and the actual contender→contender→administrator chain are valid. With three nodes this is a tiny bounded check, not a general lock graph framework.

Print the accepted bounded rows/edges, including both contenders. On timeout print the last bounded snapshot plus job completion flags before failing, so a future refusal is diagnosable. Do not infer or print arbitrary query bodies beyond the fixed short prefix. Retain the administrator lock until this prerequisite succeeds or fails through normal unwinding.

After release, preserve every existing substantive assertion: both real jobs complete, exactly one `probe` and one `breaker_open`, the winning tenant/attempt/nonce/acquisition clock equals the provider row, exact retry returns the same receipt without any row/clock change, and the loser cannot revalidate. Preserve cancellation/join/connection cleanup and the finite outer deadline. No longer wait, weaker product assertion, extra privilege, fake lock or production code change is needed.

## Other saved failures

The seven saved settlement errors identify the separate SQL variable qualification failure (`settle_fictional_inference_attempt.outcomes`). Root owns its preserved schema successor. Later subcase assertions about probe availability occur after failed settlement cleanup and are consistent with unreleased earlier probes, but this investigation does not independently diagnose them as new product defects. Run the preserved corrected composition before proposing additional cures. No behavior is accepted because a setup assertion is fixed.

## Bound evidence

- Failed selected test: `f52915eed7acfe66b93e732d379305931d235129a6acd12ae23a9e100f10aefa`.
- Inherited helper module: `c0873edb8691677ed84590940ba39ddf4c013a67fa2f40d21a5b27d33f289027`.
- `rehearsal-v2/run01/tests.txt`: `2ca376e34f42c05669e8225c69e8fb30282788f1bfbc8918fc6d090b12590fa9`.
- `rehearsal-v2/run01/child-terminal.txt`: `0a3f15bd549ac3cfe3367b4f37ee335b8a3a5fb6780a6a9de00d6afbd0307d6e`.
- Saved child/parent results rehashed respectively: `e1c913edc42a477db8473e75dc63e5b5235ab5b5db7c982a5656b767c3cb0dcd` / `7496a0405740e5dd2e5ff728e392d65dae258eb952b508e3c1836ec793cbbfe9`. These hashes identify the inspected run; this report is not its independent full outcome audit.
