# Independent code review two: notice approval integrity

Review in progress, 2026-09-14. Base `eb18e296d91b619dfa7359eb26694c789e6d84c7`; HEAD `33c8c225c982054a55cc72dbd7b52fdd0af746ae`; branch `codex/approval-review-regression`. Full changed-path starting hashes are in `code-review-two-manifest-start.json` beside this report. Report-only independent reviewer; made none of the submitted code. T2 subject; off-cliff review and fictional isolated runtime probes. No product, canon, gates, parked packages, vault, hidden tests, founder sheets or secrets changed or accessed beyond the permitted public repo instructions.

## Finding F1 (provisional while confirming)

[P1] (confidence: 10/10 for the observed failure) `web/src/console/CaseRoom.test.tsx::withRefuse` and `offers the refusal on pending_approval` do not wait for the new authenticated sign-panel fetch. `withRefuse` only waits for `.casenote`; the test then immediately asserts `.theact:not(.refuseact) .signhold` exists (line 802–803). SignPanel now intentionally renders only after a separate asynchronous review response. The targeted command below exits 1, with this assertion failing and 64 tests passing. This is a test synchronization regression, not evidence that the live sign panel never appears. Preserve the asserted signature/refusal behavior and wait for its async ready state.

Command: `npm --prefix web test -- src/console/ApprovalReview.test.tsx src/console/CaseRoom.test.tsx`. Evidence: `code-review-two-ui.txt`.

## Completed runtime evidence

`SPINE_TEST_WORKER=24131 python3 -m unittest packages.spine.tests.test_approval_review packages.spine.tests.test_notify_compose -v` exited 0: `Ran 33 tests in 69.750s`, `OK`. Split: 10 methods in ApprovalReview and 23 methods across test_notify_compose. Capture: `code-review-two-targeted.txt`.

Worker 24131 was checked absent before startup. No other worker or container touched.

## Recorded continuation

Independent probes for term changes, retained-proof reconstruction, concurrent signatures, nested rollback, no-row-write review, and actual cross-tenant flat misses are running. Final verdict and limitations will be appended after these and final byte checks.

## Completed pass and final verdict on the currently reviewed bytes

**DO NOT LAND.** F1 is cured and independently rechecked. F2 below remains a privacy-boundary defect in the new review response. This is an ordinary independent code review, not the separate comprehensive adversarial stage or a landing/gate approval.

The final changed-path manifest is `code-review-two-manifest-final.json`, sha256 `a7e85f047e2972b44bd2f86c602c47ab6c3509f497595f0cfedde6a2485b1897`. It binds all 19 submitted paths (6 product files, 9 test files, 4 evidence files); each path and its individual digest are enumerated in that manifest. Between the initial and final snapshots, only `packages/spine/tests/test_approval_review.py` and `web/src/console/CaseRoom.test.tsx` changed. Product bytes stayed fixed throughout these tests. No file in the submitted change was treated as exempt. This report's verdict must be rechecked if its bound product bytes change.

### F1 disposition: cured

The one failing targeted UI assertion was repeated in isolation and failed again: `npm --prefix web test -- src/console/CaseRoom.test.tsx -t 'offers the refusal on pending_approval'` exited 1 (1 failed, 62 excluded by the explicit name filter). `code-review-two-ui-confirm.txt` retains that reproduction.

The parent supplied the correction. The final tests retain the two positive signature assertions and all refusal/negative assertions, with bounded `waitFor` around the async positive states. `withRefuse` also waits for the authenticated review to settle to either the sign panel or the honest error panel when a seat and eligible state exist; it does not require a successful sign panel for an uncountable audience. This preserves the intended assertion instead of weakening it. My rerun of both complete relevant UI files exited 0: 65 passed (63 CaseRoom tests + 2 ApprovalReview tests). Capture: `code-review-two-ui-recheck.txt`.

The parent also disclosed a suite-integrity refusal of the aliased class setup. I did not discover that failure independently. I inspected its cure: an explicit class-owned `start_db`, the same fictional fixture setup, connection close, and `stop_db`, replacing the setup/teardown aliases. No assertion was removed. My independent final run of all 10 ApprovalReview tests plus `test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE` exited 0: 11 tests, `OK`, 16.665s. Capture: `code-review-two-final-backend-recheck.txt`.

### F2: graph-scoped dependency flags are exposed by an operator-only endpoint

[P1] (confidence: 9/10, source-confirmed) `packages/spine/notify/approval_review.py::review_for_artifact` (lines 18–25), `api/console_api.py::console_approval_review` (1640–1650), and `web/src/console/CaseRoom.tsx`'s audience-evidence block expose restricted flags without the graph-release authorization boundary.

This concern was first signaled to me by the parent from the other code reviewer. I then independently read the governing passage and traced the actual new response and UI. I do not claim discovery credit or a runtime reproduction of the other reviewer's fixture.

The governing sentence is `ARCHITECTURE.md` §5.6, Audience-view restraint (line 723): “declared-dependency flags are visible only to the roles the graph release names”. The insider-misuse threat row in §7.4 also names this role boundary. In the new route, the sole access dependency is `operator: WitnessedOperator = Depends(require_operator)`. `require_operator` resolves a valid tenant-bound operator but does not resolve any graph release role. Its returned `WitnessedOperator` contains operator identity, handle, display name, tenant and campus; no graph-scoped entitlement is checked by the review reader.

The new review builder directly includes `"artifact": artifact`. `compose.py::rendering_artifact` groups traces using `t.get("declared", False)` and `t.get("high_need", False)` and emits those exact flags in `criteria_trace`; the below-k branch suppresses `sample`, not `criteria_trace`. The new UI explicitly renders `trace.declared ? ' · declared dependency' : ''` and `trace.high_need ? ' · additional support need' : ''`. Thus an authenticated operator can obtain those flags and group counts without any proof that the graph release granted that role. A small-audience sample suppression does not cure the separate flag-visibility rule.

Falsifiable consequence: create a supported sealed assessment with declared-dependency/high-need evidence, fetch the new approval-review route using an ordinary valid operator without a graph-role grant, and observe those flags in the response and UI. The new regression fixture covers membership audiences but does not establish this distinct role boundary. The older stored artifact is not authorization to add a new read surface over all its fields.

Required disposition: keep the new review surface from disclosing the restricted flags until the graph-defined authority is actually established, while preserving exact content/audience commitment and historical proof behavior. A correction must be reviewed as code and exercised through the authenticated route; merely hiding the UI labels leaves the response leak. No gate, sealed rule, or acceptance floor should be changed to admit it. I did not author a cure or decide a new graph policy.

## Independent behavior and proof checks

The following are the successful parts of this review; none cancels F2.

| Obligation | Evidence checked |
|---|---|
| Required console review; actor and snapshot stay server-derived | `ApproveIn` requires a 64-character lowercase hex commitment with extras forbidden; route retains `require_operator` and passes only its witnessed handle. `read_approval_review` and `_record_approval` both derive `NEWEST_SNAPSHOT` from tenant/card/lineage. New HTTP regressions passed for missing review, stale replacement, different notice and changed operator. |
| One displayed review feeds the POST | `SignPanel` builds its acting body/count/owner/urgency/expiry from the authenticated response; `ReviewSignPanel` submits that response's commitment. Both new UI regressions passed, including differing public/review values and stale refusal without automatic resend. |
| Full commitment and mutable terms | `review_for_artifact` commits the entire artifact, the full existing `snapshot_commitment`, format, normalized tenant/notice/card/audience identities, actor and current terms. Independent probes changed owner, urgency, expiry and safety flag; every old review refused, fresh review differed and succeeded. |
| Stable content and supported snapshot insertion | `locked_notice` takes a transaction-scoped tenant/card/lineage advisory lock before `FOR UPDATE`, rechecks card/lineage and holds the row through rendering/comparison/signature. `seal_assessment` takes the same key before its insert. Both snapshot winning orders and the instruction-writer competition passed with measured PostgreSQL blocking-pid evidence. |
| Atomic signature and retained proof | Independent two-connection signing probe yielded one success, one refusal, one approval and one approval event. Injected event failure leaves no approval/transition/event. Independent outer-transaction failure also rolled a successful nested signature back. A real fold into `spine.events` retained the exact commitment context: recombining retained approval artifact with event terms reproduced the original review SHA-256, and event terms contained no second artifact/body. |
| Tenant miss and row-write behavior | An independent fixture created a real notice in another fictional tenant. Its HTTP review response and an absent UUID both returned identical 404 content. Independent before/after counts of approvals, notices, impact_snapshots, event_staging, audiences and events were unchanged by a review GET; the public card read acquired none of the new review/trace fields. This verifies tenant scope, not F2's missing role scope. |
| Cancellation and confession compatibility | Two independent off-tree UI probes armed a sign, then changed operator or card before the hold completed; neither sent a POST. Six existing confession tests passed for exact snapshot binding, newer same-lineage refusal with whole-act rollback, original correcting actor/reason, active freeze refusal, urgency floor, and final freeze recheck after approval. |
| Historical behavior and submitted claims | `artifact_hash` and `snapshot_commitment` formats remain unchanged; existing signed-content composition checks passed. Reviewed the red-first commits/captures and the new brief/design record; no new evidence was relayed as an already completed full oracle or comprehensive adversarial verdict. |

## Runtime captures, with counts defined per run

- `code-review-two-targeted.txt`: 33 passed, split 10 approval-review methods and 23 composition methods, 69.750s. Initial product and test bytes.
- `code-review-two-probes.txt`: 16 passed, split 6 independently authored probes and 10 imported ApprovalReview tests collected by unittest, 33.865s. The imported class was collected a second time; this is not 16 new independent probes. Driver retained as `code-review-two-probes.py`.
- `code-review-two-confession.txt`: the six explicitly selected existing confession safeguards named above passed, 15.239s.
- `code-review-two-ui-cancellation.txt`: 2 independently authored cancellation tests passed, 2.65s. Driver/config retained in `code-review-two-ui-probes/`, importing the real product component without modifying it.
- `code-review-two-ui-recheck.txt`: both complete relevant UI files passed, 65 tests, 9.24s.
- `code-review-two-final-backend-recheck.txt`: final explicit fixture setup and database-isolation guard passed, 11 tests, 16.665s.

These runs overlap deliberately; they are not summed as a unique-test total. All database probes used worker `24131` only. The worker was checked absent before start and after final cleanup; final `docker ps -a --filter name='^spine-intake-test-pg-24131$' --format '{{.Names}}'` returned no names.

## Limits and accounting

I did not run another full oracle, CI, a provider send, activation, deployment, live-browser visual/accessibility verification, privileged-SQL attack suite, or the separate comprehensive adversarial stage. DOM tests do not prove layout or full accessibility. The existing timed hold, transaction-time/UUID newest definition, cooperative Python writer scope, final freeze-check/commit window, and postapproval expiry policy remain explicitly unclaimed by this cure. I found no supported production lock-order cycle in the inspected callers; arbitrary caller-held row locks or privileged SQL are not an impossibility-proof claim.

The skill's review checklist informed the pass; its fix-first, cross-review import and persistent telemetry behaviors were not used to override this task's report-only and independent scope. No code or gate was edited by this reviewer. The only authored artifacts are this report, its hashes/captures and off-tree probe drivers. The first off-tree UI launch failed because its working directory did not yet exist; I created that directory and reran the same probe. No source behavior was inferred from that setup failure.

The session instrument disagreed with its stored in-flight claim (dirty work under a declared `none`) and could not verify GitHub/checkpoint freshness; those known orientation limits were not treated as product facts. Its pins matched the required Card hash and Vision digest.

Recorded stop: independent review complete on the bound bytes, approval withheld for F2. Next action: parent adjudicates and prepares the bounded privacy cure, then returns its exact diff for an independent recheck. No parked package is a dependency or has been advanced.


## Cure design challenge: proof export is not a restricted opening store

The parent requested a further design check before changing product bytes. This does not change the DO NOT LAND verdict above. A safe projection plus immutable snapshot ID alone would not retain the stated full-artifact precondition: a renderer or K_THRESHOLD change can change the artifact with the same immutable snapshot. A public SHA over the hidden full artifact also permits offline guesses over low-entropy flags.

The proposed deterministic blinding (HMAC of domain and canonical full review), followed by SHA-256 of a separate domain, the fixed-length blinding and full review, can make the precondition opaque until an opening is disclosed. However, retaining that opening and full private context in the current approval event would defeat the new privacy boundary after export. I independently traced `console_api.py::console_card_export`: it uses only `Depends(require_operator)`, with no graph role. `proof/export.py::export_card` copies the full tenant chain, including each event payload, verbatim. Calling this event "protected" would confuse operator authentication with the graph-release entitlement F2 requires.

A sound version must keep the opening, full digest and any private context out of both the review response and broadly exported event. An option discussed with the parent is a reserved, versioned proof-metadata field within the existing protected approval JSONB, with only public context and commitment in the event, no duplicated body, and explicit canonicalization that reconstructs the original rendering artifact without the proof metadata. This is a proposed engineering option, not an approved implementation. It requires independent recheck of its storage boundary, full artifact coverage, canonicalization, immutable retained proof, and historical hash compatibility. A plain HMAC-only precondition is simpler but would not earn the currently claimed keyless rederivation from retained approval/event. No acceptance condition or storage policy was silently relaxed.


Follow-up design decision supplied by the parent: prefer an additive nullable 32-byte `approvals.review_opening` column over proof metadata in the rendering artifact. I independently checked `0006_approvals_and_projections.sql`: the table has FORCE RLS and an ENABLE ALWAYS INSERT-only trigger over the whole row. The current ordinary operator API does not expose the complete approval row; export reads event/checkpoint rows instead. `0116` already grants the runtime table access, so no added role grant is needed for the column. This storage choice preserves the exact historical artifact and hash shape and is preferable to the JSON alternative above. Conditions supplied for concrete recheck: NULL compatibility for historical/internal approvals, exact byte-length constraint, atomic opening insertion, unchanged whole-row immutability, no opening or full snapshot digest in ordinary responses/events/export including canonical bytes, versioned domain/canonicalization, and keyless reconstruction by a verifier holding the restricted approval row and event. This is still a design assessment; final approval awaits submitted code and fresh targeted evidence.


## Cure disposition — 2026-09-14

The independently rechecked privacy cure is approved for the ordinary code-review stage on the exact 21-file manifest in `code-review-two-cure.md`. That report closes F1/F2 on the cured bytes, records fresh runtime evidence and limits, and preserves every prior refusal in this file. It is not approval of the original leaking implementation, a landing approval, or the separate comprehensive adversarial stage.
