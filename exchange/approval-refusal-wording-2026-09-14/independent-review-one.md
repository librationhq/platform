# Independent review — approval-refusal wording correction

Reviewed 2026-09-14 by `/root/d10_v2_review_one`. Root made this delta; I made
none of it. This was T0, off-cliff, report-only examination. I wrote only this
report and `review-one-verification.json`. No product, catalog, canon, Git ref,
gate, provider, protected material or parked package was changed.

**I approve the bounded two-file delta. No blocking finding remains within
this review's scope.** The approval covers patch SHA-256
`578610058c757972ce8cbe2a0089e357c10b56d245ce270cd3808ea0408a07e2`
on the exact source hashes recorded in `source-manifest.json`. It is neither
a fresh approval of the entire 21-file feature nor evidence that the full
candidate is ready to land. Prior feature reviews cover their old bytes;
integration verification, the existing D10 refusal and the ordinary landing
requirements remain separate.

I read the README, patch, generator, driver, source manifest, verification
record and both raw test captures. I checked the existing `record_approval`
wrapper and mismatch branch, `locked_notice`, the commitment derivation, the
HTTP handler, changed test methods and database assertions. I also read the
already proposed wording in `BUILDOUT-WORDING-DECISION-2026-09-14.md`, under
“Related wording correction and complete inventory.”

The correction is truthful at the predicate that emits it. `record_approval`
enters `locked_notice`'s transaction and locks before `_record_approval`
derives the current artifact. `review_for_artifact` binds the terms, actor,
artifact, snapshot digest and current key. A mismatch therefore does not
establish that the notice or audience changed: the key or acting identity
can differ while the displayed view stays identical. The exception is raised
before the approval INSERT, notice UPDATE and `notice.approved` event INSERT
for this attempt. The HTTP handler turns that `ValueError` into the same 409
with its detail. Its authenticated actor, body validation and tenant scope
are unchanged.

“This attempt did not record an approval” states that limited outcome. It
does not claim that no approval exists anywhere, that some earlier request
failed, that the notice is safe, or that recipients were reached. The first
sentence states the failed review precondition; the final instruction asks
for another review before confirmation without authorizing an automatic retry
or introducing a new approval path. This is the exact factual server-detail
correction proposed in the wording packet, not a seventh founder-ratified
frontend sentence and not an amendment to approval policy.

The test changes strengthen the claim rather than moving the acceptance bar:

- Key rotation now checks the draft's state, absent approval reference,
  absent approval rows and absent approval event before comparing the exact
  corrected detail. The fresh review's view remains identical, and a fresh
  commitment still succeeds.
- The wrong-notice test first establishes a real valid approval on the first
  notice. It then demonstrates that the second notice remains unsigned and
  the earlier approval row and artifact remain unchanged after refusal. This
  tests the reason for the attempt-scoped wording while preserving the
  nontransferability check.
- The changed-operator test retains the unsigned-state assertions, confirms
  the view is unchanged for the new operator and checks the same exact 409
  detail.
- The concurrency test's exception substring changes to the new wording.
  Its actual lock-wait witness and post-race unsigned-state checks remain;
  it is not converted into a message-only test.

My independent mechanical verification established that the compose AST
changes in **exactly one string constant**: replacing the old full message
with the new full message makes the ASTs otherwise identical. All 15 existing
test method names remain. I applied the patch only to a disposable overlay of
the two explicitly named old files; both resulting files exactly match the
candidate digests. I independently recomputed every digest listed by
`verification.json`, including the raw captures and driver. These results are
recorded in `review-one-verification.json`.

The recorded test evidence is appropriately bounded and internally
consistent. The old implementation's three selected tests each reach the
exact-wording assertion after their preceding database checks, then fail
because the old sentence differs. The candidate capture shows all 15 tests
passing, including concurrency, rollback and retained private-opening checks.
The driver seats candidate compose in the module import path before loading
the app/test module; it leaves the test's real PostgreSQL operations and
worktree dependencies intact. It does not substitute successful database
results or stub the mismatch predicate. Its Docker wrapper limits resources,
requires the existing image and binds only loopback. Both captures retain the
existing deprecation warning and report removal of their owned container.

I did **not** perform another database run or independently re-observe the
old container's cleanup. The three-red/fifteen-green results are the maker's
recorded executions, whose source binding, driver and failure/pass traces I
reviewed. My independent executions were the AST comparison, hash checks and
finite-patch reconstruction. Repeating a database module for an otherwise
identical one-string product AST change would add little evidence here.
These results do not qualify a release migration runner, production database,
real identity provider, browser usability, assistive technology or the full
oracle.

The narrow correction should accompany a fresh integrated verification of
the changed approval feature. This report supplies one independent approval
of this exact delta and grants no enactment or merge authority. No additional
founder policy decision is identified by this change.

For the exact two-file delta and stated scope: SAFE TO LAND
