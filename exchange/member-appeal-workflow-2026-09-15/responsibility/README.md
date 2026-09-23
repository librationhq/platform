# Appeal responsibility preparation

T0/off-cliff, exchange-only. This is a trusted storage primitive for linked and
unanchored appeals, not an authorized appeal endpoint or a landing candidate.

`candidate04/responsibility.py` appends an immutable responsibility revision
inside the caller's owned tenant transaction. The original waiting time survives
routing; an established deadline cannot disappear or move later. Unassigned
owners and unconfigured clocks stay explicit. Expected revisions reject stale
updates. An exact source retry returns the original rows; reuse for a changed
transition or another appeal in the tenant is refused.

A recorded human answer changes the answer duty to `action_recorded`. Every duty
remains outstanding with proof `not_evaluated`. A `should_have_been` answer also
opens a separate correction duty in the same savepoint. A failure cannot leave
half of this primitive's pair committed. The actual producer must abort its
outer transaction on failure to roll back its earlier decision/staging writes.

The primitive checks agreement with the retained parent and staged structural
metadata. Opening concerns are compared by PostgreSQL JSONB semantics, without
including them in the responsibility digest. The digest binds normalized actor,
source identity/time, transition metadata and applicable decision/destination.
It does not establish protected-content integrity, authentication, permission,
ratified policy, active staffing, sealing, contact or completion.

The eventual producer still owes authenticated principals, current case and
shield authorization, protected references, governed route/clock configuration,
and atomic parent/staging/storage writes. The eventual reader owes case access
and proof evaluation. Escalation, paging, answer/correction closure and the UI
are separate unfinished work. No temporary pointer or `folded` Boolean is proof.
Direct privileged SQL is not sandboxed by this Python layer.

Earlier candidates and reviews remain preserved. Independent review found and
cured Python Boolean/number concern equivalence (candidate02 → 03), then source
identity reuse across appeals within a tenant (03 → 04). Actual execution and its
limits are recorded in [EVIDENCE.md](EVIDENCE.md): ten PostgreSQL tests passed,
zero failures/errors/skips. This qualifies the selected prospective storage
fixture; the integration dependencies above remain unfinished.

The independent [execution evidence review](review/EVIDENCE-REVIEW.md) accepted
the finite result and its stated limits. No repeat run was needed.
