# Notice approval review — acceptance basis

Base: `eb18e296d91b619dfa7359eb26694c789e6d84c7`.
Work class: T2, adjacent to authorization and proof integrity. Fictional
development and tests only; no real-person send, activation or deployment.

Prior governing basis: `ARCHITECTURE.md` §5.6 requires the canonical evidence
view as approved, exact content and audience binding; D-086 in `DECISIONS.md`
requires content to enter the artifact hash before the signature.
`3_Engineering.md` E3.5–E3.7 require a failing regression, independent review
and instrumented evidence. This cure implements those existing obligations.

The founder's 14 September decision session authorizes continued bounded
implementation and ordinary regression-test changes. It reserves changes to
gate/reviewer machinery, acceptance rules and thresholds, required-check
selection, or anything weakening/replacing a safeguard, and all sealed files.
The session choices are recorded off-tree in
`~/Work/libration-campaign/BUILDOUT-CHOICES-2026-09-14.md`; this paragraph records
the session statement, not a claim that an exact sealed amendment is enacted.

All four packages under `~/Work/libration-campaign/build/` remain parked.
Doctrine's §4.8b HOLD is the founder's to lift. None is a dependency for this
approval-content cure, and none may be modified, gated, merged or advanced.

## Required behavior

1. A reason alone cannot approve a notice over content the operator has not
   identified as reviewed. The console must submit a required review commitment.
2. The review is an authenticated, tenant-scoped read. Missing and cross-tenant
   notice identities have the same refusal. It creates no business rows and
   adds no richer audience data to the existing unauthenticated notice read.
3. The sign panel displays the exact review response whose commitment it
   submits: content, audience, criteria evidence and action terms must not be
   assembled from separate public and authenticated responses.
4. The server chooses the newest snapshot of the notice's own lineage.
   Neither snapshot identity nor approver identity becomes a client-controlled
   approval parameter. The actual actor remains the witnessed session operator.
5. A commitment binds the full artifact, full existing snapshot digest,
   tenant/card/notice/audience identity, current actor, and mutable action terms.
   Changing any of those after the review requires a new review and user action.
6. An unchanged review succeeds and the immutable approval stores that exact
   artifact. Its event preserves sufficient context to rederive the review
   commitment from the retained approval and event, without copying the body
   into a second permanent representation.
7. Concurrent instruction changes cannot create a split artifact or change
   content between validation and signature. Supported snapshot insertion and
   approval serialize within a tenant/card/lineage. If a changed assessment
   wins first, the stale review refuses; if approval wins first, a later
   assessment remains a later change under existing reassessment/wire rules.
8. Approval, notice transition and event are atomic, including within outer
   confession transactions. A failed act leaves no orphan approval or false
   approval event. Concurrent approvals cannot each create a permanent signature.
9. A stale refusal never automatically retries approval. The screen shows the
   refusal, replaces the review and clears the pending gesture/reason. Changing
   the review, notice or operator must not preserve an armed confirmation.
10. Existing visible-name/reason guards, content/actor rejection, lineage
    isolation, confession authority, exact confession-snapshot binding, safety
    floors, freeze refusals and historical artifact hash behavior survive.

These are acceptance conditions, not a boundary on a reviewer's attention.
Any defect or unsupported claim anywhere in the submitted change is relevant.

## Deliberately unclaimed by this cure

The existing timed sign interaction remains until the separately approved
untimed-confirmation amendment is implemented. This cure does not claim full
accessibility acceptance or full platform readiness.

The existing transaction-time/UUID definition of newest remains; this cure does
not turn it into a monotonic seal order. Python lineage coordination covers the
supported snapshot writer, not arbitrary privileged SQL. The existing final
freeze-check/commit window and postapproval expiry policy remain separate work.
No full recipient list, member identity view, new outward authority, hidden
evaluation access, immutable storage activation or parked-package cure is added.

## Regression history

`fb89a80` records the first six failing HTTP regressions and their output before
backend implementation. The reason-only stale-content request returned 200 and
inserted an approval. `33c8c22` records two failing UI regressions before changing
`CaseRoom.tsx`. These are local test-history commits, not landed or green claims.
The captures are retained under `evidence/captures/approval-review*-red-*`.

Further ordinary concurrency/rollback witnesses and adaptations of existing
HTTP fixtures accompany the cure. They preserve the older asserted guard
properties while supplying the newly required review precondition. No oracle,
required-check selection, acceptance floor, sealed file or schema migration is
changed by the proposed implementation.

## Privacy review correction — 14 September, before any landing

The first code review refused the new preview: its complete artifact exposed
`declared`/`high_need` groupings and sampled dependency references to either
fictional operator without the graph-role authority required by ARCHITECTURE
§5.6. The finding was driven through the real declaration/assessment producer
for audiences of one and six, not merely inferred from source. Local commit
`8cdf05d` preserves the failing regression and capture. That refusal stands
against the first implementation; only independent review of the cure can close it.

This corrects required behavior 3 and the earlier description of what the screen
shows: it renders one **uniform, allowlisted safe projection** of the complete
artifact, containing exact content/selection inputs, audience count, snapshot
identity and criteria version. The response has the same shape for ordinary
and protected audiences. Restricted trace groups, flags, sample references,
suppression states and the private snapshot digest are absent. The screen
plainly says restricted audience evidence is unavailable in this view. This is
not a claim that the full scoped audience-review experience is complete.

Required behaviors 5 and 6 keep their complete-artifact binding. A plain public
hash would permit guesses about hidden low-entropy fields, so the new binding
uses a private, input-dependent opening derived by domain-separated HMAC from
the existing server session key. The submitted SHA-256 commitment covers that
fixed-length opening and the canonical complete review. A key change between
review and approval requires a fresh review; no new secret seating is needed.

The opening is retained only in the new nullable 32-byte `review_opening`
column beside the existing immutable approval artifact and snapshot digest.
Migration 0124 adds the column and its migration-ledger row. This supersedes
the earlier statement that no schema migration accompanies this cure. It adds
no role grant and changes no historical rendering artifact or hash format.
Existing historical/internal approvals have no opening. The existing whole-row
INSERT-only trigger protects the new column.

The exported event retains only the commitment and safe action context.
Neither the opening nor the private snapshot digest goes into it. A verifier
with the retained approval row and event reconstructs the commitment without
the live renderer, database lookup or current server key. Possessing an opening
would permit guessing hidden inputs, so keeping it out of GET, POST, ledger,
notice reads and exported payload/canonical bytes is a tested requirement.
The new tests also drive a hidden rendering-policy change with an unchanged
visible projection, and require the old review to refuse.

This storage/proof correction does not implement the separately parked P0
package, and does not imply graph-role audience access, real-data activation,
full accessibility acceptance or complete platform readiness.
