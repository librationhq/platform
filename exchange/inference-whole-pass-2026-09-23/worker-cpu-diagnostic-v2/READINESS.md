# Independent readiness — CPU observer correction v2

2026-09-23 · `/root/whole_pass_independent_review` · T0 static only; maker of no inputs. No target execution.

**HOLD: one final-verdict timing gap remains.** Preserve this disabled candidate and correct only its final diagnostic-error/overflow check before enabling.

Exact inputs: `run_db.py` 28963 bytes, `58924a28fcc39a0574573e501d94edf8f2757372bade1ccabef134d74ceaae49`; `SELECTION.json` 63593 bytes, `ba37ae5c51899b6ae4067e8c9f6524ecfd926f3cbe50591505fd6c876f6eb210`; `launcher.patch` 7479 bytes, `3fbda820c8b4f35d3f61d5369f8932caddedd7339a9cef4c28699d2939625389`.

I reproduced the exact patch, compared all six operational function ASTs (only `child` differs), and rehashed all 279 structured selector references. Source08, source07 pipeline, original test, 81 module/160 SQL closure, clocks, runtime, forbidden identities and owned lifecycle remain unchanged. The four failed CPU1 outputs are bound and preserved.

The exact `_PassState` type check correctly avoids treating the source inspector's string local as pipeline state. The always-forbidden guard runs first. A bounded list of at most eight observer exception type names is recorded under the same lock, followed by bare re-raise; it neither substitutes product results nor records sensitive exception text. The initial test-success condition now refuses recorded observer errors.

P1, narrow instrument finding: the new `not record['diagnostic_errors']` condition is evaluated immediately after the test suite, before the final thread-draining block. That block may wait for still-running selected operations. If one produces an observer exception during that interval, is caught by product handling, and terminates before cleanup completes, the error list becomes nonempty while the existing thread/profile checks still permit `passed=True`. The final post-cleanup predicate rechecks guards/drift but neither diagnostic errors nor overflow. Thus the promised no-observer-error verdict is not closed over the actual observation lifetime. The same timing hole applies to late overflow.

Minimal cure: include both `not record['diagnostic_errors']` and `not record['diagnostic_overflow']` in the final predicate after thread draining/profile shutdown. Keep all product/test/runtime inputs and prior failed outcome unchanged. No broader instrumentation or product rewrite is needed. CPU1 outcome audit is `1c2ead1457b3df46459e576569d7fd6658b80182e961dd265808489da42072b9`; it remains failed and cannot support performance conclusions.
