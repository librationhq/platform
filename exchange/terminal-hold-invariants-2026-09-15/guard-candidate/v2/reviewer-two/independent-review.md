# Independent terminal guard v2 review

15 September 2026. Reviewer two; T0/off-cliff, report-only. I authored neither the guard nor its design or discovery cure. I reviewed the eight-target runtime/test guard delta and the subsequent one-target discovery change. This review does not turn inherited source or another reviewer's verdict into new evidence.

**Bounded verdict: SAFE TO LAND for the exact storage/protocol/test-integration candidate identified below, subject to the coupled release dependencies already declared. This is not approval to deploy the guard by itself, enact a safeguard, use a door identity, or declare the platform complete.** No new material defect was established by this review. The known correction-constructor incompatibility and other release dependencies remain unresolved, rather than waived.

## Exact subject

| Artifact | SHA-256 |
| --- | --- |
| v2 cumulative 34-target patch | `a376e07e8c4c6a19d0fe872e1260b7016f53c8e697f93aeafe61354b1a09c306` |
| v2 one-target test delta | `6e81fd2cf3c3d0922c1b80712a4730f148b266d09aa74f48ed0f981f2d0b682d` |
| v2 source manifest | `d18664ea7d0f388fcf9160d8bf95cb6da8ec2f8e6f4ee95a479fc86e17475c87` |
| v2 README as read | `306629e7d713d99496aa25fd2132abc8b922234e42c63d1c4219ab268d61148e` |
| Migration 0126 | `4c4717fae88d152fac2fafac5c9b09c1f5f9287fa4f17cbe8c85610ec217c044` |
| Parent-lock helper | `f2f9c8b2afce08f984c1525cf26a880169f85fdbfaa9b0d35f3582601d7945df` |
| Holds review helper | `48a9f01c93798b14493aba8a803ded74335f6de6439063ce66d88daac6daccb9` |
| Notice action review helper | `f6c23e6084a1cbd25fe086f4828bdf9e01a1a44ddf79c7011bc5fcebe498f985` |
| Console API | `ea6774b9e5cff26582be5b6c093a4a77de1ebec25c566187bf54fb30eacf0601` |
| v2 terminal tests | `f47db5ada605716ee67a8c74a26b416e912e2d6079a1abad2c5028cdb5fab880` |

The runtime remains the frozen predecessor `bf2fa3282a336882b40a664efea1bf119469b266c4e146e369b4a0d9d51cca6a`, over the inherited 31-target Holds server `88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8`. v2 changes only the terminal test module. I verified all 34 candidates and recorded actual-original bindings, 33 unchanged predecessor targets, 17 named dependencies, 124 bootstrap migration hashes and 21 frozen-original bindings. My own parser reconstructed both patches in memory with exact hunk/context/count matching and no fuzz; no patch touched the product tree.

## Findings from source and independent execution

The SQL implements the existing `statespec/explore.py` predicates without adding a task-count interpretation. I1 applies to every base with completed protect. I5 applies to exactly resolved, closed_unverified, closed_not_campus and merged; it examines audience statuses, the three live notice states and **stale_pending**. I6 applies only to active plus completed protect. Reopened correction is not excused from I1; resolved_pending_proof is not silently promoted into I5's terminal set. Existing row-local checks remain present.

All three constraint triggers are deferred initially, `ENABLE ALWAYS`, without WHEN clauses. They derive old/new parent identities and read the final stored rows. Their invoker-rights VOLATILE validator locks the parent with NO KEY UPDATE, then uses separate READ COMMITTED queries. It does not lock child rows while holding that parent. The Python helper requires an enclosing transaction and READ COMMITTED, sorts the complete supplied UUID set, and returns a freshly read scalar tuple after any wait. It does not claim to discover an omitted multicard dependency for a caller.

For the changed HTTP actions, the new parent lock is before final same-cookie authentication. Holds and notice commitments include the actual parent tuple as hidden binding data. Raw reason, actor fields and public result shapes do not change. The existing child lock order is retained. Notice approval/refusal catches only `card_hold_i1`, `card_hold_i5` and `card_hold_i6` as the corresponding existing 409 refusal, outside the transaction context's commit. Unrelated CheckViolation faults are re-raised. A return value computed inside the context cannot escape a failed commit as HTTP success.

**My actual PostgreSQL run: 8 methods passed in 47.224 seconds**, comprising six independently authored methods and two explicitly selected maintained notice controls. I did not rerun or claim the maker's full 80 methods.

| Independent check | Observed result |
| --- | --- |
| I1 failure at SET CONSTRAINTS IMMEDIATE inside a savepoint | Named I1 refusal; staged event and inner tuple change rolled back; outer earlier change survived; legitimate repair and terminal transition then committed. |
| Clean immediate constraint flush followed by re-deferral and an invalid active/completed/live final state | Named I6 refusal; card and newly inserted approval rolled back. An earlier clean flush did not silence later checks. |
| Matching app-role write followed by changing tenant context before commit | InsufficientPrivilege, with no persisted audience. Restoring the correct uppercase spelling of the same tenant UUID admitted the subsequent legal write. |
| Transient unserved child inserted and then deleted before terminal commit | Final clean terminal committed. Queued INSERT/DELETE images did not invent a remaining obligation. This is a raw storage probe, not authorization for a product deletion workflow. |
| Nonterminal I1 completion versus a concurrent new obligation, both commit orders | The losing transaction waited on the parent and then refused with I1; the winner's valid state survived. No terminal transition was needed to exercise the invariant. |
| Campus display name changes while Holds preparation/final waits on the parent, both discharge and notice ending | All four cases returned 409, preserving the obligation/notice. The old full actor was not accepted after the wait. |
| Maintained real terminal-approval control | 409 with no approval or approval event surviving rollback. |
| Maintained notice-refusal control on a clean terminal | 200; the new enforcement did not impose approval's prerequisites on refusal. |

Fixture details are explicit: existing Python 3.12.14, existing PostgreSQL18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, all 126 exact migrations, checked-unused worker4298, loopback9799, 1 GiB, 2 CPUs, 256 PIDs, no image pull. Existing test helpers supplied fictional cards/actors and lock-blocker observations. My runner bounded and label-checked every container start/removal. It verified worker4298 absent after final cleanup. No other worker was altered.

The initial attempt failed at Docker socket access before any fixture started; `pg-probes.txt` and `probe_pg-denied.py` preserve it. The authorized run is separately captured. Before that run I corrected an unexecuted probe's invented overlay spelling to the actual `handoff_confirmed` enum and simplified a comprehension; this is not credited as a runtime finding. The existing Starlette/httpx warning was retained without installing or changing dependencies.

## Discovery correction

I inspected the v2 delta and full final terminal test source. Imported fixture TestCase classes were replaced by module references, and the two formerly inherited suites now inherit unittest.TestCase while borrowing only necessary helper methods. The preflight fixture locates its exact migration through db_util.MIGRATIONS. No runtime code or test assertion was removed by v2.

My own `unittest.TestLoader.discover` on exactly the submitted module selected **33 unique intended tests**, matching its method definitions: Storage26, ReviewLocks2, NoticeLocks4, CorrectionDependency1. No intended method was absent and no imported suite was added. The predecessor's recorded 223-case discovery and the maker's failed lifetime assertion remain predecessor evidence; I did not rewrite them or claim to have rerun their executions. The selected PG run also exercised the corrected NoticeLocks fixture delegation successfully.

## Exact copy classification under D10

Basis: the selected bounded delegation at `BUILDOUT-WORDING-DECISION-2026-09-14.md` lines38–48. Selection is not enactment of its initial guard/authority amendment. These are technical diagnoses of the current contract, not new founder-authored wording.

| Exact text | Classification and behavioral basis |
| --- | --- |
| `Card hold validation requires READ COMMITTED` | Routine technical diagnostic: the SQL explicitly rejects other isolation levels. |
| `Card hold validation has no matching tenant visibility` | Routine technical diagnostic: non-bypass current role must have the matching tenant context; late mismatch was independently refused. |
| `Card hold validation requires its readable parent` | Routine technical diagnostic: no readable locked parent cannot be treated as a clean child set. |
| `I1: completed protect has unmet obligations` | Routine diagnostic of the existing I1 predicate; it grants no new ending authority. |
| `I5: a terminal card retains a hold` | Routine diagnostic of the existing I5 predicate, using stale_pending rather than inferred task absence. |
| `I6: active completed protect has an in-flight notice` | Routine diagnostic of the existing active-only I6 predicate. |
| `Hold preflight requires complete migration-role visibility` | Routine migration diagnostic, true of the explicit super/bypass-role requirement; not an assurance of historical reconciliation. |
| `Card hold locks require one enclosing transaction.` | Routine technical failure/recovery condition, supported by the transaction-state test. |
| `Card hold locks require READ COMMITTED isolation.` | Routine technical failure/recovery condition, supported by the actual isolation check. |
| `No card is readable for this hold action.` | Routine limited absence statement; it does not assert that no card exists outside the readable context. |

The SQL details include tenant/card/counts for diagnostics, but this change does not expose them as new notice-response copy. Notice 409s reuse exactly: “This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming.” and “This review cannot be used for this notice refusal. This attempt did not record a notice refusal. Review it again before confirming.” Both are routine factual refusal/recovery text here because the failed transaction has rolled back. Holds' existing `_a_refusal` avoids echoing driver row values. No new outward instruction, success assurance, policy threshold, privacy promise or approval consequence is admitted. The **guard and required-check changes themselves remain reserved safeguard work**, regardless of this copy classification.

## Remaining release dependencies and limits

1. The existing direct correction constructor inserts a fresh unserved audience. On a reopened completed-protect card that contradicts I1; the predecessor's concrete failing-path witness is retained in the final test source. This review did not rerun that witness or excuse the incompatibility. Ended-anchor, harmed-snapshot and merged-survivor mapping remain required before composing the release.
2. `route/apply.py` still constructs a partial/default CardState and can overwrite unaffected axes in its base-only mode. Three persistent SQL invariants are not a complete actual-state transition evaluator. Complete terminal performers and resolved_pending_proof's transition obligations remain owed.
3. A raw legacy task may coexist with false stale_pending. This guard deliberately does not certify task absence, implement task/flag reconciliation, or invent a stronger invariant. Real legacy-data preflight/reconciliation requires separate evidence and authority.
4. Sorted complete parent-set acquisition is a caller protocol. Arbitrary unsorted multicard DML may still deadlock and must roll back. I have not qualified every application writer, future transfer/deletion path, production workload, migration availability window or per-row validation cost at scale.
5. No full oracle, schema/authority enactment, deployed UI journey, historical outer-review proof, durable outcome reconciliation or complete-platform acceptance was performed. All four parked campaign packages remain untouched.

Evidence: `source-check.json`, `source-check.txt`, `source_check.py`, `probe_pg.py`, `pg-results.json`, `pg-probes-authorized.txt`, and the preserved denied-attempt pair. `verification.json` binds their exact digests and this report. This report is a bounded independent review, not the independent door identity or permission to advance a landing.

Evidence precision: the copy table’s “transaction-state test” means the explicit INTRANS condition inspected in the helper. The eight executed methods listed above do not include a separate call outside an enclosing transaction; no additional behavioral case is being credited.
