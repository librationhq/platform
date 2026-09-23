# Independent v5 retained-regression outcome audit

2026-09-23. `/root/whole_regression_review`, maker of none of the product, tests or execution instrument. T0/off-cliff review of saved evidence using static reads, JSON parsing, hashes and source comparison only. No target imports, SQL, Docker calls, rerun or cure by this reviewer.

**FAILED.** The bounded fictional run completed with 37 methods, one failure entry and seven error entries across five distinct methods. Exactly 32 methods have explicit top-level `ok` lines. All eight ordered-observer methods and the initial two-protocol dispatch method passed. These are useful component results; they do not make the full regression, whole-worker implementation or platform qualified.

## Exact evidence

All paths in this table are under this directory. Independently computed hashes and byte counts match the saved parent output bindings.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `run01/parent-results.json` | 148817 | `de1d881d6b914566d11daa8cc38b1b6a0ae7979a60636a6fc1bed7be785ab8d0` |
| `run01/child-results.json` | 248818 | `f909426d84edae09ac54cf87eac0b6c13cfa74c3b67637763073a73e34ec3d09` |
| `run01/tests.txt` | 25010 | `7a165fa688f2f1ee360e6963f2db8916ea86f0dcdd8c9ac723b8913c2370070f` |
| `run01/child-terminal.txt` | 19832 | `cd93e4014c87930276158a02958c1143113d3dec616503e0a823142517ad3bd2` |

The parent records the exact enabled runner `092c091b076d9aaaaf06637d2cfe273f7cfe706ff2702778d1a4cba8a05ad4ed`, selector `3a3fc396f123362ab2adc271018fb8f8ef07a69809d509e043b8947218226a4a`, runtime manifest `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946` and qualified runtime result `e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132` approved in `ENABLING-REVIEW.md`. All 493 structured reference occurrences across 252 unique paths in the enabled selector and preparation still match their frozen hashes and recorded byte counts. The original v4 failure and admission diagnostic remain unchanged evidence.

Saved parent/child `passed` are false; child exit code is 1. The test report records 241.086 seconds; child elapsed is 242.4499340839684 seconds; parent elapsed is 264.75463920796756 seconds. These remain inside the unchanged 300-second child and 420-second parent main-work bounds. No interruption is recorded. Root separately reports its enclosing session 17531 was consumed with exit 1; this reviewer audited the saved artifacts rather than that tool session.

## Population and remaining failures

The 37 top-level textual IDs exactly reproduce selector execution order, with no duplicates or omissions. Child JSON stores the same population sorted, as the reviewed runner specifies. There are no skips, expected failures or unexpected successes. The explicit clean counts are Composition 7/9, Acceptance 6/8, Terminal 4/5, Effective 7/7 and Ordered 8/8. This count comes from the `ok` lines, not subtraction of subtest errors from methods.

| Affected method | Actual evidence | Limit of this run |
| --- | --- | --- |
| `CompositionContracts.test_local_binding_protection_stage_and_production_refusals` | The `stage` subtest expected `DispatchStopped('dependency_unavailable')`; it instead gets `DispatchUncertain` at candidate02 composition line 479. The passive observer records original `psycopg.errors.RaiseException`, SQLSTATE `P0001`, primary `Prior-round run map differs`, from `check_fictional_pass_inputs` line 19, then `DispatchStopped('database_uncertain')`. | This is a concrete prior-round rejection being presented as database uncertainty. Other subtests continue, but this subtest's post-rejection assertions are not reached. This audit does not approve any exception-mapping cure. |
| `CompositionContracts.test_same_attempt_concurrency_and_true_commit_ack_loss` | The breaker-denied second attempt returns outcome `not_dispatched`; line 377 expects `local_failure`. The earlier actual serialized claim race has already passed its assertions and printed `DISPATCH_CLAIM_RACE`, with one provider request. | The breaker assertion stops the method before its subsequent stop-reason/no-call checks and before the four-phase lost-acknowledgment loop. The classification difference must be reconciled with the governing contract and reviewed; a failed historical expectation alone does not establish which label should win. Other passing methods independently exercise particular lost acknowledgments. |
| `AcceptanceContracts.test_withdrawal_both_orders_expiry_wait_and_source_loss` | After acceptance wins the first locking order, withdrawal finishes and historical read succeeds. The first current-use assertion at line 232 expects `QualificationUnavailable`; raw `psycopg.ProgrammingError: Fictional attempt current binding unavailable` escapes candidate01 acceptance line 252. Context names the qualification check called from `check_fictional_pass_inputs` line 97. | The opposite withdrawal order, expiry-wait case and later source-loss cases in this method are not reached. The database rejects current use, but the expected typed boundary is broken. |
| `AcceptanceContracts.test_historical_identity_is_not_current_use_or_new_completion` | Historical identity negatives, ordinary edit/growth current use, withdrawal, historical read and exact historical record retry precede the failure. At line 444 the same raw qualification error escapes where `QualificationUnavailable` is expected. | Later same-candidate/new-epoch ABA, replacement qualification, new-pass and final identity checks in this method are not reached. |
| `TerminalContracts.test_restart_nonpositive_projection_retains_time_identity_and_history` | Four subtests (`refusal`, `truncated`, `socket`, `identity`) reach line 178. Each expects `CompletionUnavailable` after the pass is superseded; each receives raw `psycopg.errors.RaiseException: Current pass head differs`, from `check_fictional_pass_inputs` line 34. | In each subtest, fresh-connection projection, retained logical time/UTC month, output cause, source references and unchanged card assertions have already completed. Its later exact re-projection/history/health checks and staging cleanup/re-projection assertions are not reached. These four errors are one affected method. |

The source at `require_current_fictional_results` calls the new SQL helper before the typed Python checks that these acceptance/terminal tests expected to reject. The saved traces therefore support the concrete boundary regressions above. They do not justify broad conversion of every database error, suppression of genuine uncertainty, altered safety predicates or relaxed expectations.

The passive diagnostic contains its maximum twelve unique observations. Besides the concrete prior-round rejection, it includes expected protection/binding/deadline/claim exceptions and deliberately injected SQL faults `PX981`/`PX982`. Its capacity is exhausted; missing later observations are not evidence of missing later exceptions. The saved ordinary failure tracebacks establish the acceptance and superseded-head errors independently of that observer.

## What was actually reached

The initial method completes both Anthropic and OpenAI-compatible fictional transports, checking exact request/capture facts, one settlement, phases and usage. The previous `55000` unassigned-record failure no longer prevents admission on that exercised path. The full suite still fails for the reasons above.

All eight ordered-observer methods complete cleanly, including actual whole-frame prefix races under the original 6/30-second settings, independent partial replacement, identical-final suppression and added refusal, final publication before delayed parsing, timely owned completion despite delayed settlement, exact post-wire process-control propagation, cursor negatives and exact retries, real observation-commit acknowledgment loss, and genuine synthetic pre-upgrade decimal history plus v2 controls. The terminal log includes six `ORDERED_REAL_RACE` observations, four `ORDERED_POSTWIRE_CONTROL` observations, the cursor-negative record, actual dropped observation COMMIT followed by retained-identity reconciliation, and decimal-history controls. Timed scheduling and profile barriers remain disclosed instrument behavior; this is not uninstrumented performance qualification.

The seven effective-spend methods also complete. Their record distinguishes explicit arrival-time fixtures, synthetic legacy SQL inputs and compatibility fixtures from actual old SQL before upgrade. The passing decimal-history method's genuine pre-upgrade evidence must not be generalized to the separate fixtures explicitly marked `preupgrade_history=false`.

Passing component methods additionally cover their stated request, withdrawal-before-write, deadline, terminal fault, acceptance, metering and structural guards. They do not supply the branches skipped inside failed methods, nor do they execute the new whole-worker orchestration.

## Instrument and cleanup audit

All 154 saved SQL applications match the frozen selection in order: the retained first 152, candidate05 schema in slot 153, then the exact two-function grant file. All 154 `psql` commands return zero and retain `ON_ERROR_STOP=1`. The only nonzero preparatory command results are three initial `pg_isready` polls, followed by readiness success; they are not SQL-application failures.

All 48 selected module origins and hashes match, including the four empty initializers. The child records 433 module origins and 391 observed runtime/source file hashes; all 391 current file hashes match the saved observations. Fifteen observed external native image hashes also match their files and the bound manifest's native entries. Saved host product/kernel equal the manifest; the two system-image identities remain the declared macOS host-trust basis, not standalone image hashes. Public default CA file bindings remain unchanged before/after/final, with no TLS or CA-directory-content qualification claimed.

The eleven forbidden code identities are retained; `forbidden_calls` and `audit_refusals` are empty. Startup/runtime/input drift arrays are empty, parent input drift is empty, no cache is created, and no unexpected live thread remains after cleanup. Global call guard integrity, test profile restoration and final host revalidation are true. The endpoints stay numeric loopback: database 9878, HTTP 9890 and relay 9891. Native libpq confinement is the selected explicit fictional-DSN boundary, not a universal Python-socket isolation claim.

The exact owned container is `35d5cee1e078434f964f5d0eabaf580054de09649d06d366a54392c5f59112f8`, named `libration-source-fence-07778292050a48ef9e7db438ed6b67a4`, with matching owner label `07778292050a48ef9e7db438ed6b67a4` and pinned image. Saved inspections confirm that identity before cleanup. The saved `rm -f -v` targets that exact ID and returns zero; the final exact-name query returns no container. Parent records `child_reaped=true` and `owned_container_absent=true`. This is an audit of saved cleanup evidence, not a new live Docker query.

The run is honest failed evidence with meaningful newly reached component coverage. It supplies no whole-pass seven-stage/worker lifecycle qualification, production/provider qualification, activation, platform-completion claim, merge authorization or change to founder reservations. Preserve this run and the earlier failed runs; any cure, test-expectation amendment and successor execution need their own exact review.
