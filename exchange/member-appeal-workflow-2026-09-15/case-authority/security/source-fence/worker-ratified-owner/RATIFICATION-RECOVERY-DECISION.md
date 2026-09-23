# Decision: replace an unresolved ratification without rewriting history

Prepared 2026-09-19 by the root hand. T0/off-cliff decision preparation for a
future T2 recovery capability. **Proposed, not ratified or implemented.**
Existing reserved amendment, vocabulary, review and landing requirements remain.

## The concrete problem

A human ratification can be quarantined instead of published. Its old claims
must not silently regain authority when staging content is later erased. The
prospective engineering cure preserves minimal source identities and defers
routing while an identity remains unresolved. It also refuses automatic work
when historical coverage is unknown.

That safety cure exposes a genuine recovery gap: selected migration 0128 gives
each staging identity one immutable publication-or-quarantine outcome. A
quarantined identity cannot subsequently publish under the same identity,
even if all raw content survives. The existing intake reentry expressly rejects
fold-shaped events; it is not this recovery act.

Sources: [0128 outcome contract](../../../../../r3-receipt-engagement-2026-09-15/v2/files/db/migrations/0128_fold_outcomes_keep_their_actual_source.sql),
`packages/spine/intake/damper.py:1301–1313`, and
`packages/spine/store/fold.py:195–210`. The full source/hash evidence is in
[the independent review](RETENTION-GAP-REVIEW.md) and
[the authority supplement](RETENTION-GAP-AUTHORITY-SUPPLEMENT.md).

## First recommendation: a current human replacement, bound to specific sources

Approve the following substantive policy for preparation of its exact sealed
contract and implementation:

1. An operator who currently has authority to ratify this case may propose a
   **current replacement**, within the same campus and existing case-access
   boundaries. This is the operator's present judgment. It does not attribute,
   authenticate, restore or backdate the earlier human act.
2. The operator reviews the identified unresolved source records, what evidence
   remains, what is unavailable, and the current case. The decision binds the
   exact reviewed source identities, the current replacement and a reason. A
   meaningful change invalidates confirmation. Missing evidence is disclosed;
   insufficient grounds for a responsible current assessment keep the source
   unresolved. No missing actor or past claim is inferred.
3. Record the replacement through the ordinary validated human-ratification
   path and record a distinct, explicit replacement disposition. Both records
   retain the current actor and their precise relationship. Their representations
   follow the existing privacy and immutable-record rules; raw old content is
   neither restored nor copied for convenience.
4. Discharge only the specifically named source obligations, and only after
   the replacement's exact publication and the governed disposition are
   durably established. Submission, staging, a quarantine outcome, deletion,
   elapsed time or a reconciliation timestamp cannot release them. A failed
   replacement leaves the original obligations unresolved. Duplicate attempts
   must not create duplicate authority or a second release.
5. Preserve the original outcome and uncertainty. The record says that a
   current decision replaced an unresolved source for current routing; it
   never says the original act was published, historically authenticated,
   contacted, safe or completed. The verifier must distinguish immutable
   evidence from operational metadata and disclose missing historical proof.
6. Release of a source blocker does not itself route, send, close the case,
   cancel an emergency duty, clear another safety/appeal/freeze constraint,
   or confer approval on a notice. All current eligibility and approval rules
   are checked again. No unnamed source is discharged, and this act cannot
   certify an entire population's unknown historical coverage.
7. This grants no general cancellation, automatic fallback, retrospective
   attribution, new recipient, new outward call or new retention purpose or
   duration. Applicable existing plural-human/freeze requirements continue.

This is preferred because it restores an accountable operational path without
making the founder personally adjudicate routine failed publications. It uses
the existing present-day ratification responsibility; it does not make an
operator a witness to another person's past act.

Costs and risks: a protected review surface, explicit disposition/proof contract,
publication linkage, duplicate/concurrency handling and failure-path tests are
necessary. An operator could still make a mistaken current assessment; exact
review binding, honest missing-evidence states and preserved safety constraints
make that judgment visible and challengeable. A replacement that has already
influenced routing or people cannot be made harmless by deleting a record.
Corrections must be prospective and traceable.

Scope and sequence: capture, fail-closed coverage, producer honesty and metadata
visibility can proceed before this decision. The complete quarantine-recovery
journey cannot. Approval of this direction does not substitute for the exact
reserved vocabulary/contract amendment or qualified code. Real-use activation
and the four parked packages remain separate.

## Second recommendation: founder disposition of each affected source

Retain case-by-case founder judgment until a general replacement policy is
ratified. The system keeps unresolved sources visible and defers automatic
routing; it must still provide truthful human responsibility and escalation.
This reduces delegated discretion but makes recovery depend on founder
availability and does not provide a sustainable complete operator journey.
It is appropriate only if the founder wants personal control while evaluating
the replacement policy or if qualified campus operator responsibility cannot
yet be established.

Automatic discharge, keeping raw content forever, and rewriting an old actor
are not credible alternatives: none supplies the missing human authority,
and none repairs the immutable-outcome constraint honestly.

The recommendation would change if an already-ratified source supplies a
different recovery authority, if current operators lack the relevant case
authority, or if implementation cannot bind release to both exact records.
Narrowing future delegation is reversible; already performed human judgments
and immutable disclosures are not erased by narrowing it later.

## Required scope qualification after independent challenge

This qualification is part of the proposal and narrows clauses 1–4 above.
It corrects the initial draft's overbroad use of “unresolved”: a live pending
source could publish after its replacement and regain authority under the
existing greatest-folded-seq rule. That outcome is not authorized.

Only a terminally quarantined source, or an erased source that demonstrably
cannot publish or be recreated under enforced source-identity guards, is
eligible. A missing row or an operator's assertion of finality is insufficient.
The reviewed artifact binds that eligibility as well as the identities and
replacement. Recheck it atomically with the disposition; a concurrent original
publication or other material eligibility change invalidates confirmation.
An original that has published must follow the existing published-ratification
semantics. A source still capable of future publication stays unresolved;
this policy does not cancel it or change claim ordering.

A current replacement cannot reconstruct lost safety facts. It is an explicit
current assessment with the missing history disclosed. Where that uncertainty
prevents a responsible assessment, replacement cannot release the source.
Existing emergency and other safety obligations remain independently binding.

The case-by-case founder alternative requires the same source-bound disposition,
evidence, privacy and safety bars, and its reserved enactment. It is not a
manual metadata bypass. Neither option treats a decision in this conversation
as already implemented or as permission to rewrite an old outcome.
