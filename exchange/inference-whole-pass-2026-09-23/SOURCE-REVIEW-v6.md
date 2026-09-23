# Independent source review v6 — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`; maker of none of the candidate product sources. T0, off-cliff, report-only. I inspected the frozen successor's changed functions, complete patches and relevant unchanged registry, attempt, qualification/source SQL, completion and transaction-owner paths. I read the retained regression outcome and the specific affected test expectations. No target imports, SQL, tests, runtime probes, Git, canon or parked-package work occurred. The only authored artifacts are this review and the preceding `TYPE-BOUNDARY-REVIEW-NOTES.md`.

**Verdict: source-level approval of candidate06 for a separately reviewed, bounded fictional qualification run. No concrete blocking source defect found in this successor.** This is not a runtime pass, whole-pass qualification, gate or landing approval. Earlier source reviews, refusals, failed runs and limitations remain preserved.

## Exact reviewed candidate

`BINDINGS-v6.json` is 41,890 bytes with SHA-256 `89adc943c52af140583eb5720050e2b3cfb3eb8242aa8a828393068d5880fd5d`. `STATIC-v6.json` is SHA-256 `48158fb31e2ddf1d98f5a470c9960ec2d285dcd2676e49175b6f72a156578ea0`.

| Successor | SHA-256 |
| --- | --- |
| `candidate06/acceptance.py` | `ba9ccb267a373787f2f22c8dbc6e8809b23b3abde2ce9e0cf166a1ceaae8e57e` |
| `candidate06/composition.py` | `b1a80c52110e262993a1a962e2b80f8d1993bed2119e3e54c80f6fd8969eac4d` |
| `candidate06/schema.sql` | `34809a94639e712e5e1d98910a90caf0119f5891dce6386654b3f6782efa7421` |

An isolated stdlib-only inspection independently verified all 172 structured reference occurrences across 145 unique paths, including byte counts where present; no mismatch was found. All 76 selected Python modules parse, including the 11 empty initializers. The selected Python map differs from v5 only for acceptance and composition. The three stored v6 patches exactly reproduce independently generated predecessor/successor diffs.

There are exactly 13 additions of ` USING ERRCODE='PPI01'` in the SQL successor. Removing those exact additions reproduces candidate05 SQL byte for byte. Thus no SQL predicate, lock mode/order, function grant, member association, source check, clock check or remaining function body changed. The new schema replaces the whole-pass extension's existing final slot; predecessor and successor must not both be applied.

The Python import additions use the existing external `psycopg` dependency and `CompletionUnavailable` defined in the already-selected completion module. They add no internal module dependency or top-level acceptance/composition cycle. These checks establish static bindings and syntax, not executable behavior.

## The actual refusal regression is addressed narrowly

The retained v5 evidence showed a concrete prior-round mismatch becoming `DispatchUncertain`, withdrawn qualification escaping as raw SQL, and a superseded pass escaping as raw SQL rather than the established completion refusal. Candidate06 preserves each refusal while restoring the typed boundary.

The acceptance helper still requires exact UUID run identities and an exact same-pass map. It discovers usable prior stages from the same immutable run/acceptance association as the SQL guard. It now acquires the complete sorted union of those stages and the next called stage before per-stage current reads or card/pass locking. The `effect` label is excluded. When there are no usable stages, it does not demand current qualification for immutable nonpositive evidence or call the registry with an empty tuple.

Canonical current qualification is checked next. Withdrawal, malformed current candidate or expiry therefore still raises `QualificationUnavailable`. Each usable attempt is then compared against the canonical binding, including authorization epoch, configuration epoch, candidate generation and routing revision. An active republished candidate with a changed authorization epoch still raises `AttemptUnavailable`; it is not misdescribed as an unavailable candidate. Caching these immutable admissions avoids rereading them without changing their checks.

The full SQL guard then runs. Its discovery matches the already-owned complete set, and subsequent narrower registry/attempt operations only reacquire relevant owned heads. SQL independently retains scope, exact prior-stage shape, current card/head, conclusion-bound effect authority, source ancestry, structural U5 event/fields, accepted association, dependency DAG, usable qualification/source/time and nonpositive terminal-identity checks. It still samples qualification validity after card/pass waits. The later source-observation and attempt-time checks remain present. No earlier Python success becomes authority to bypass SQL.

Only the guard's own explicit domain refusals receive `PPI01`. The immediate acceptance call converts exactly that code to `CompletionUnavailable`; its immediate `PQL01` and the separate final attempt-time call's `PQL01` become `QualificationUnavailable`. Nested source errors and other SQL errors are reraised unchanged. The `try` blocks do not surround the caller's COMMIT and do not retry an aborted owner.

## Dispatch behavior and uncertainty stay distinct

Public dispatch now checks the actual prior-round key sets: none for U1; U1 for U2/U3/U4; U1 through structural U5 for U6/U7/U8. Both claims and run-reference maps must match, values must be UUIDs and identities must be distinct. Invalid shape stops as `dependency_unavailable` before a flight or database owner is created. This retains the committed DAG rather than admitting an arbitrary subset.

`_Flight._owned` adds only the existing `CompletionUnavailable` type to its qualification/attempt refusal branch, producing `current_binding`. The established `DispatchStopped` cases are retained. Arbitrary database failures, failed connection closure and lost transaction acknowledgment still use the existing uncertainty path; deadlines remain their existing stopped/uncertain cases. There is no blanket `P0001` mapping, driver-message parsing, transport retry or new settlement/health behavior.

The class import comes from completion, not acceptance. Source-error guards and process-control handling are unchanged. The public dispatch's early map refusal is not a statement about a call that already happened; admitted calls continue through the existing receipt, settlement and recovery ownership paths.

## Specific preservation and verification obligations

The retained acceptance regression requires a raw `Result protection unavailable` source error when same-owner shredding is discovered at outer COMMIT, and the exact injected `PX974` for a deferred COMMIT fault. Candidate06's immediate, code-specific conversion leaves both paths outside its catch scope. The existing current-use tests still require qualification refusal after withdrawal and attempt refusal after real same-candidate authorization ABA. Those expectations should remain strict.

The whole-journey draft's effect-withdrawal assertion currently expecting raw `PQL01` must instead follow the restored API and expect `registry.QualificationUnavailable`, preserving all no-tail, card and exact-conclusion assertions. This is a deliberate test expectation change requiring its own review, not permission to weaken the refusal. Direct SQL witnesses retain their own exact SQL boundaries.

The v5 breaker-denial expectation discrepancy is separate: candidate06 does not change the existing `not_dispatched` behavior or policy. Any retained-test expectation correction needs its declared source/contract basis and review. The five affected v5 methods and the branches their failures prevented from running remain unqualified until a successor run completes them.

A bounded retained regression should verify both withdrawal orders, post-lock-wait expiry, same-candidate reauthorization, replacement configuration, superseded nonpositive history, invalid prior map, source loss and real lost COMMIT acknowledgments. The separate whole-pass suite still owes connected seven-called-stage/structural-U5 behavior, whole-worker cleanup and control scheduling, exact conclusion/effect checks, durable recovery, no duplicate request/health sample, source minimization and all declared acceptance cases. Parsing and hash checks supply none of that runtime evidence.

The current source continues to be an explicit fictional lane. Production qualification, a complete Q5 late-safety/event consumer, responsible operator recovery surfaces, full platform completion and founder-reserved activation remain outside this approval. The retained process-local evidence and bound CPython cleanup-witness limits remain as previously reviewed.

**APPROVED at source level for separately reviewed bounded fictional qualification; runtime and landing approval remain unestablished.**
