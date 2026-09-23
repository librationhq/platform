# Independent reviewer TWO: APPROVED

T0/off-cliff, exchange-only. APPROVED for the cumulative four-target Holds delta on the supplied common selected61 baseline. No material finding remains in this reviewed scope. This is a source-bound component review, not landing or activation authority.

I am a nonauthor of the candidate. I read no peer review or verdict and delegated no work. I independently inspected the cumulative patch, its target code and named transaction/session/domain dependencies, independently reconstructed it, and authored five PostgreSQL challenge methods. The maker's historical runtime results are not counted as my execution.

Bound candidate:

- Source manifest: `0a9708b80be1fcf9f667dc9e24d3c17dbe4dcb99d9cc2fa3279a56a0e50dc054`.
- Cumulative four-target patch: `520c43cbdde1494f6bc9c42b8923fc6d560a387071af1e1bf54ffcce5f071e5c`.
- Runtime API: `2697c63534b346fe77e5073d2dc79b86f35e04e8b7a51dc130dfc7a4caa470f4`.
- README: `39cb6d22c6ae1cec61d971b3816c85c2ae39cdbd0670266930a136ceeadf2b5c`; evidence manifest: `f7b9a4ae5b6c32e57a270473e3de50def66e63a9823ed16bde5a1873ab6690a2`.

Dispatch correction: root initially paired the cumulative digest with `v2/candidate.patch`. I reported the mismatch; root confirmed `v2/cumulative.patch` is the intended review object. `v2/candidate.patch` is the separate two-test successor, digest `d45619f16a949d05236bb62a0cd029d9514920ed2ffac02798612c5a7c66b577`. No source changed during that clarification.

The exact cumulative patch reconstructed from the selected61 source map with zero fuzz or offset, producing all four selected target digests. The result selects62 files, with58 baseline entries unaffected and one added test module. All59 selected Python files compile. Normal module discovery yields exactly53 unique cases (19+29+5). Only the two authorized existing collection/lifecycle checker methods ran, with their glob adapter limited to the three changed test paths; both passed. An AST comparison confirms `_holds_review_or_act` is the only changed top-level runtime node. All62 selected files were rechecked after execution.

The runtime change reuses the existing tenant owner and session reader. Nested domain savepoints retain the reviewed actor, target, full commitment, lock order, performers and receipt verification. The fallback guard runs after the inner savepoint unwinds but inside the owned transaction; it can therefore read the current session without querying an aborted transaction. Unmapped PostgreSQL errors bypass that fallback. The outer error mapper now also sees commit failures. The existing broad IntegrityError-to409 rule remains intact; an unfamiliar integrity failure is not promised to be500. The current token verifier checks expiry, and the post-wait same-cookie guard precedes returning target review or domain refusal; the independent disabled-session probe confirms that branch with an actual changed target and actual lock wait.

The ordinary test edits remove imported TestCase duplication, keep explicit per-class database construction, update the connection hook, and strengthen the obsolete stale-refusal expectation with unchanged-state/no-event assertions. The v2 wait helper uses LOCAL timeout. Its standalone blocker keeps its own SESSION timeout on a connection that closes. Pool cleanup now compares the observed prior timeout rather than assuming zero.

Actual independent PostgreSQL execution: **5 methods passed, zero failures/errors/skips**, 17.179 seconds reported by unittest; 17.528 seconds including runner cleanup. Fourteen refusal scenarios and eight successful recovery confirmations were exercised:

| Independently conceived challenge | Observed result |
| --- | --- |
| Real mutation followed by SQL42883, all three acts | HTTP500, original SQLSTATE preserved, only the ordinary pre-action guard call, state/events/delivery rolled back, recovery200 |
| Real mutation followed by domain ValueError, all three acts | HTTP409; both guard calls INTRANS with zero staged events, full rollback, recovery200 |
| Disabled seat plus changed target after actual PostgreSQL wait, all three acts in prepare and confirm | Six exact flat401 responses, no target echo or action event |
| Actual350ms statement timeout while a notice row remained locked | Observed blocking PID, SQL57014/HTTP500, no state/event/delivery mutation, recovery200 |
| Unfamiliar deferred23505 constraint failure on notice resolution | HTTP409 with original SQLSTATE/constraint, state/event/delivery rollback, recovery200 |

All methods used a one-connection client pool as `spine_app`, observed NOSUPERUSER/NOBYPASSRLS and seven relevant FORCE-RLS tables owned by another role. Each method and intermediate failure checks returned the same physical connection idle, with empty tenant/owner-marker context and its original **11s** timeout. No existing candidate test method was rerun; fixture setup, target builders, HTTP helpers and the real-wait synchronizer were reused. The finite fixture loader was adapted from the named maker runner solely for the final source map, reviewer directory and exclusive worker identity.

The run bound288 input files before execution, observed no input changes and no unbound repository imports. Worker4317 on loopback9818 used cached image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, `--pull=never`, 1GiB, 2CPU and256PIDs. Preflight required container absence, a free port and the exact image. Cleanup checked the unique ownership label, removed only that container and its volumes, and confirmed absence. The initial default-sandbox Docker read was denied at the socket; the authorized bounded run succeeded through escalation. No failed runtime/checker evidence was discarded.

Limits: historical127 fictional schema and a client connection pool; no current-migration/P0, actual server transaction-pooler, entire ancestry, full-platform or full-oracle qualification. I did not rerun the maker's53-method matrix or separately rerun its expiry matrix. No product/canon, Git/index/ref/remote, vault, parked campaign/build package, provider/account/settings/spend or activation change was made. All authored artifacts are in this reviewer-two directory. Review work is stopped; root may adjudicate this bound verdict with the other independent review.

Evidence: `static-results.json`, `reconstruction.txt`, `integrity.txt`, `probes.py`, `run_env.py`, `run.py`, `run01/inputs.json`, `run01/sources.json`, `run01/tests.txt`, `run01/results.json`, `runtime-transcript.txt`, and `final-verification.json`.
