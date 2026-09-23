# Approval-refusal wording — independent review two

**Bounded verdict: SAFE TO LAND for this exact two-file correction.** No P0,
P1 or P2 finding was established in the submitted delta. This is an independent
review of the sentence and strengthened regressions, not approval of the whole
approval-integrity feature, its full integration, or any reserved landing act.

Reviewer: `/root/d10_v2_review_two`, independently of the maker and reviewer
one. I did not read or rely on reviewer one's report. Role and work performed:
delegated T0, off-cliff preparation; report and verification artifacts only.

## Exact binding and independent checks

Candidate patch SHA-256:
`578610058c757972ce8cbe2a0089e357c10b56d245ce270cd3808ea0408a07e2`.

| Target | Source SHA-256 | Candidate SHA-256 |
|---|---|---|
| `packages/spine/notify/compose.py` | `b5d937254916a75985ddde1be7a1601ae788d9a9f3276481c5cafb128448bfea` | `69eac757e596dd2c2900b5e20743cf14b95acc67e704092811d0d2303e9b3164` |
| `packages/spine/tests/test_approval_review.py` | `3f85fef7a19f9416c33393537ea8f252cafafe2145bf6c1f6ff3128e667f938b` | `7e758b78125860fe0ed52e459ffa105f953f1aa1547e664051faca1dc27130d8` |

I read the README, patch, preparation generator, driver, both manifests and
both raw test captures. I independently verified every digest in the two
manifests against the actual files. Applying the patch to a temporary copy of
only the two named source files reproduced both exact candidate hashes.
No live source, index or repository reference was changed.

An independent AST comparison established that `compose.py` differs by
exactly **one string constant**. Replacing that candidate constant with the
original reproduces the original AST, excluding location metadata. Thus no
predicate, exception type, call, lock, authorization check or write was
changed. Both versions retain the same 15 test methods. Only the three named
context methods and the existing concurrency method changed; the common
message assertion was added as a helper.

Commands and fresh results are reproducible with `review-two-verify.py`, whose
output is `review-two-verification.json`. That record also binds the current
API, lock, review-construction and database-test-helper files inspected as
context. Those current hashes are review context, not a retrospective claim
that the original test captures independently recorded every dependency hash.

## Why this sentence is accurate

The candidate says:

> This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming.

The sentence is emitted only when the supplied review commitment differs from
the commitment freshly derived for the current locked notice terms, actor,
artifact and server binding key. A mismatch establishes an unusable review
for this approval. It does not identify which input changed. Server-key
rotation, a different actor and a commitment from another notice are all
concrete counterexamples to the old claim that the notice or its audience
necessarily changed.

`record_approval` holds the existing `locked_notice` transaction while calling
`_record_approval`. The latter performs its validation and current-artifact
reads, then compares the commitment. The changed `ValueError` is raised before
the `INSERT INTO spine.approvals`, the approval-reference/state update on
`spine.notices`, and the `notice.approved` event insertion. The helper producing
the commitment reads the snapshot and computes the binding; it does not
record an approval. The attempt therefore reaches none of those approval
writes when this sentence is emitted. Existing transaction/lock semantics
remain in place.

The console endpoint still obtains the actor from `require_operator`, accepts
the reason and existing commitment shape, and maps this `ValueError` to HTTP
409 with the server's detail. It neither records a success nor returns an
approval identifier on this branch. Other attempts or already existing
approvals are outside the sentence's expressly bounded claim.

The final instruction asks for the existing fresh-review step. It does not
authorize an automatic approval, change who may approve, promise that a new
review will necessarily qualify, or imply that unrelated approvals were
reversed. The constant contains no additional sensitive or internal detail.

## Regression and evidence assessment

The modified tests preserve or strengthen the behavioral checks:

- **Key rotation:** refusal is followed by the existing notice remaining
  draft with no approval reference, zero approval rows for the card and zero
  approval events. The fresh visible view equals the former view. The new
  refusal must be exactly HTTP 409 and the proposed text; a fresh review then
  still approves successfully in the candidate run.
- **Wrong notice:** the test first creates a real successful approval on the
  first notice. Reusing its commitment for the second notice leaves the second
  card unsigned and preserves the first card's approval identifier and sealed
  artifact. This is a meaningful counterexample to an unqualified statement
  that nothing was approved.
- **Changed actor:** the second signed-in operator receives the same visible
  view but cannot reuse the first actor's commitment. The unsigned-state
  checks remain and the exact response assertion is added.
- **Concurrency:** the existing PostgreSQL blocking-PID witness, same-count
  reassessment, awaited refusal, and final unsigned-state checks remain. Only
  the expected substring of the refusal changes. The test was not weakened
  into accepting any error or merely inspecting a mock call.

I audited, rather than repeated, the two real-PostgreSQL invocations. In the
unchanged-compose run, the three selected tests fail specifically at the new
message equality assertion, after their preceding database assertions and
HTTP status checks pass. The capture reports `Ran 3 tests`, three failures,
and cleanup. The candidate capture reports all 15 methods passing, including
the concurrency and event-write rollback witnesses, and cleanup.

The driver's module loading occurs before the application/test imports. It
sets the canonical compose module and package attribute to the candidate in
the candidate run, while the old run loads unchanged compose. It does not
replace the API, approval predicate, SQL operations or HTTP client behavior
with an approval mock. It verifies source and candidate hashes before use.
Its only database-helper adjustment bounds Docker resource use, prevents an
image pull and binds the selected test port to loopback. Existing fixture and
migration code supplies the database, including the unlanded 0124 candidate.
The preserved FastAPI/Starlette deprecation warning is not hidden as a failure
or described as a qualification success.

The captured evidence supports this narrow correction. A second database run
would add little information without a specific suspected defect in the
unchanged behavior, so I did not create another container or repeat it.

## Authority and remaining limits

I independently located the exact sentence in
`~/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md`, “Related
wording correction and complete inventory.” The packet calls it a factual
cure within the existing server-detail rendering boundary and requires fresh
verification and review. This delta fulfills that proposed wording without
pretending it is a seventh member of the six exact founder-adopted frontend
strings, or a new grant to change approval policy through server messages.

This review supplies the fresh independent check for these two changed files.
It does not transfer earlier reviews to changed bytes, clear the separate D10
guard refusal, qualify the full oracle or deployed system, establish browser
usability or assistive-technology acceptance, qualify the release runner, or
permit a reserved act. Integration with the complete candidate and the actual
landing requirements remain the accountable hand's work. No canon, protected
material, parked campaign package, doctrine HOLD, provider or access setting
was changed or advanced.

SAFE TO LAND
