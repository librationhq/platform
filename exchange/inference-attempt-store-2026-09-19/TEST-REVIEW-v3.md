# Independent blocker-observer successor review

2026-09-19. T0, off-cliff, static review only. I authored neither this new observer, the attempt-store tests, nor the schema correction. I authored reused retained-pass helpers and fixtures; this is not an independent requalification of those components. No target import, test execution, SQL, Docker, provider call, Git or parked-package action occurred.

**Disposition: no material defect found in the exact test-v3 correction and PREPARATION-v4 binding. Suitable for a separately reviewed bounded execution; no passing outcome is claimed.** The schema correction has its separate `SOURCE-REVIEW-v5.md` verdict. Prior failed inputs and reports remain preserved.

| Independently hashed artifact | SHA-256 |
| --- | --- |
| `tests/test_attempt_store_v2.py` | `f52915eed7acfe66b93e732d379305931d235129a6acd12ae23a9e100f10aefa` |
| `tests/test_attempt_store_v3.py` | `48d454baf692d946736b7c41e90d5617dcf3e3c32d15b178d3e94d6eeca5dbb6` |
| `tests/blocker-chain-v3.patch` | `1c45b8fc15c2b636deb128ad2428eeac971450aab6d7e5f587337bf4aecf9022` |
| `tests/PREPARATION-v3.json` | `c818fe16dc1401583358d56226efc9338d2fc2e062ccd0d748ebd55c9a3ec97e` |
| `tests/PREPARATION-v4.json` | `f6e8c6c1b49064b4e64ee106959ea24bfa85626146e2ce25ab51d8bea2331e79` |
| `tests/BINDINGS-v4.json` | `9067f99d741d143b11037fdb352c5245db12937ec357eb6fcc0845be6e222e83` |
| Selected `schema-v5.sql` | `8319ed8e74565097be4d9afb388b5ce2775dd1be3a9d6640b06e069b269333a4` |

I read the full patch, new observer, enclosing half-open method, actual Job/connection/owner/cleanup helpers, inherited direct-blocker helper, saved failure and its independent outcome audit. Stdlib-only AST comparison confirms that the sole changed existing function is `test_half_open_has_exactly_one_owned_probe_and_retry_clock`; `blocked_pair` is the sole addition. All seven other test methods and every prior helper remain identical. The patch is the exact complete source diff. There are still eight explicitly selected methods; `load_tests` does not include inherited suites. The original 148 assertion calls remain, with three additional observer assertions, totaling 151.

The old run established one direct waiter-to-admin edge and a failed second direct-edge observation. It did not record the second waiter's actual blocker path. The successor correctly avoids declaring that unseen path. PostgreSQL permits `pg_blocking_pids` to report both conflicting holders and queued conflicting waiters; deduplicating its results is appropriate. [PostgreSQL 18 session information](https://www.postgresql.org/docs/18/functions-info.html#FUNCTIONS-INFO-SESSION).

The new observer samples exactly the two actual job backend PIDs and the admin backend PID. All three must exist and be distinct. Both jobs must remain unfinished before and after acceptance, be active in a real Lock wait, and expose the actual health-admission statement. The admin must have no blockers and remain idle inside the transaction whose preceding provider-row `FOR UPDATE` succeeded. Every contender must have blockers, all edges must stay within the three participants, and every traversed path must terminate at that admin. The finite recursive check rejects self-edges, cycles, outside/zero blockers and dead ends. It admits either direct waits or a measured contender-to-contender-to-admin chain. The admin transaction cannot release its row until the observer returns or unwinds. Stable owned connections plus the unfinished-job checks are the identity basis; additional application-name or backend-start sampling is unnecessary for this finite fixture.

One SQL statement reduces sampling skew, but activity rows and lock-manager calls are not a globally atomic lock snapshot. The report must therefore describe observed blocker paths, not a universal lock proof. The four-second polling budget is unchanged in spirit; individual observer statements retain the inherited 14-second statement timeout, so this is not a hard four-second whole-call deadline. Polling sleeps do not substitute for blocker evidence. Normal connection, cancellation and bounded join cleanup remains unchanged.

After the lock is released, the existing substantive checks remain exact: one `probe` and one `breaker_open`; both jobs complete; winner tenant/attempt/nonce/acquisition time match the health row; retry returns the same receipt without changing the health row or clock; the losing attempt cannot revalidate. No success return, SQL result, source fence or health implementation is mocked, replaced or bypassed.

I independently rehashed all 206 preparation reference occurrences across 199 distinct files, with zero mismatches. The selected composition remains 26 whole modules, four actual empty packages, 139 ordered SQL inputs, eight exact method IDs and loopback port 9876. Only module alias `attempt_store_contracts` changes to test-v3; only zero-based SQL index 137 changes to schema-v5. Helper-v2, the fixture, first 137 SQL entries, final fixture, runtime, configuration, method IDs and qualified-runtime evidence are unchanged. Added references preserve predecessor failure/correction evidence. The original real 120-second lease schedule and its 240-second child / 360-second parent preparation budgets are not removed or shortened.

This review does not convert the earlier four failures and seven errors into passes. The corrected settlement behavior, complete contention schedule, delayed outcomes, pretransport deadline cases and commit-fault recovery require their actual assertions to finish in the fresh run. Exact launcher review, execution and independent outcome audit remain separate obligations; production qualification and dispatch/source authority remain outside this test slice.
