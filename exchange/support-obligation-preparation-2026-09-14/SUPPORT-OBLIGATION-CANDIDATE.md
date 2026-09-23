# R3 — Durable protected-support responsibility

14 September 2026. **T0, off-cliff, report-only preparation. Unratified candidate.**
This specifies the responsibility half of R3. It neither enacts a schema nor
finishes the coupled pre-disclosure classifier/prompt amendment. Answer 7's
protected urgent-support direction is settled; no policy answer is reopened.
The four campaign packages remain parked. No new send, reader, staff appointment,
clinical protocol, production data purpose or activation is authorized here.

The previous goal turn completed the R6 exact-text request: progress. This turn
adds the receiving/transfer contract and current-source evidence needed to avoid
reusing the repair assignment lifecycle incorrectly. Nine requests were pending
at preparation; this document asks no additional question.

## Evidence that changes the implementation choice

The adjacent [instrument](characterize_existing_assignment.py) executes six
unchanged functions extracted from `packages/spine/assign/store.py`, with
scripted SQL responses. Its [capture](characterization.json) establishes:

- An unanswered assignment takes `reassign` and stages the existing
  `assign.reassigned` and `assign.assigned` words; an acknowledged assignment
  refuses before either event is staged.
- Acknowledgment on an active card at `owner_assigned` requests `resolve_ack`.
  The instrument captures that call; it does not execute the card update.
- The actual `CardState` fields and `terminals_unblocked` predicate have no
  protected-support input. Existing emergency and escalation holds still refuse
  the corresponding probe states. This is not a demonstration of a real support
  card closing: the proposed support object does not exist.

Eight explicit source hashes are unchanged across that run. These are Python
control-flow observations with fake transaction/cursor behavior. They prove no
SQL correctness, tenant/reader authorization, concurrency, delivery, safety
classification or implemented support flow.

The source explains why these results are intentional for repair assignment:
[acknowledgment](../../packages/spine/assign/store.py#L420) advances the resolve
track, while [reassignment](../../packages/spine/assign/store.py#L493) is restricted
to an unanswered handoff. The new support duty must not manufacture repair
progress or silently widen that existing reassignment ruling.

## Candidate contract

The following clauses are proposed exact architecture/state semantics for the
eventual R3 act. Literal names and fields below are engineering recommendations,
not a request that the founder design the database. They remain candidate bytes
until that reserved act adopts the coherent R3 change.

**1. One support obligation, independent of repair.** A trusted versioned R3
decision opens a protected support obligation when it requires protected urgent
support or protected human assessment. Receipt, classification, repair progress,
emergency handoff, a page, and a notification are not acceptance of that duty.
Opening or accepting it never advances `cards.resolve` or makes a work order.
The existing emergency overlay may coexist and retains its separate authority.
Emergency handoff confirmation does not close support responsibility.

**2. Stable identity, explicit epochs.** The logical object has `obligation_id`,
`tenant_id`, current `card_id`, originating decision reference, policy version,
`opened_at`, and a positive `revision`. It has one current state:
`awaiting_acceptance`, `accepted`, or `disposition_recorded`. A new act checks the
reviewed revision; a duplicate request returns its original attributable result
without a second transition. Replayed model/intake signals refer to the existing
obligation and never reset its original waiting time. A materially new duty after
disposition opens a new linked obligation; it does not erase the old disposition.
An unresolved signal cannot be absorbed by a disposed object merely because it
has the same card id.

**3. A configured duty is not a human acceptance.** The current routing snapshot
identifies a permitted support duty, its primary and backup coverage, the policy
and configuration versions, and the applicable clock. Before acceptance the
projection says responsibility is awaiting acceptance and identifies the
configured responsible service only where disclosure is permitted. It must not
claim a person read or accepted the report. No campus/destination/deadline is
supplied by this proposal. Real activation requires staffed, ratified values and
an executable protected fallback. The 10/15-minute rehearsal settings do not
become real support promises.

**4. Acceptance is an authenticated personal act.** An eligible human accepts the
current revision after reviewing its permitted packet. Record that person's
authenticated identity and the time, with the authority/configuration used. A
model, page acknowledgment, operator name supplied by a client, or on-behalf
repair acknowledgment cannot synthesize this statement. An authorized backup or
supervisor may accept personally under the same checks; the event names that
actual person, never the absent intended recipient. The current accepting human
is the accountable contact while their authority remains valid; attendance and
availability are separately measured facts.

**5. Offer transfer without abandoning the current duty.** For an accepted duty,
an eligible current holder or a human with expressly configured support-transfer
authority may offer the duty to a different eligible human, with a required reason, current revision
and receiving scope. The offer records a target and its acceptance deadline but
does not remove the current holder. The eligible target's own authenticated
acceptance atomically records the transfer, replaces the holder, and closes the
offer. The target, live clearance, current revision and offer must still match.
A stale, expired, cancelled or superseded offer cannot transfer responsibility.
Declining or expiring an offer leaves the obligation and current holder intact
and triggers the applicable escalation; it is never disposition. Pending offers
that cease to apply receive an explicit recorded outcome, including when a
lawful disposition supersedes them. No on-behalf target acceptance is added.

**6. Revoked or unavailable holders are visible failures, not fictional owners.**
If an accepted holder loses clearance, suspend their access immediately while
preserving their historical acceptance. The present projection must not describe
them as an authorized current recipient. If the holder is unavailable, show the
measured availability without erasing accountability history. In either case,
the configured protected duty and backup/escalation mechanism must continue to
own obtaining a valid receiving human; no ordinary repair chain becomes the
fallback. A personally accepting eligible backup can take over through an
explicitly recorded transfer authorized by the configured support authority,
without requiring action by a revoked or absent holder. This is a proposed
support-specific transfer rule; it does not alter ordinary repair reassignment.

**7. Preserve elapsed responsibility and safe contact.** Keep the original
`opened_at` and each offer/acceptance time. A transfer may open its own receiving
acknowledgment clock under the ratified policy; it must not erase prior delay,
overdue escalation or the overall responsibility history. Store contact choices
and restrictions in protected mutable/shreddable material with a scoped reference
from the obligation. No preference is not permission for an arbitrary outbound
channel. Missing contact details or refusal of optional contact does not
automatically dispose of the internal duty. It also does not revoke an applicable
emergency authority. The authorized human must record the lawful next step.

**8. Disposition is a bounded human conclusion about the duty.** Only an eligible
authorized human may record a disposition, after review of the current revision,
with a reason and evidence reference. The schema requires a selected outcome:
`support_handoff_confirmed`, `optional_followup_declined`, or
`assessment_completed`. These names describe what the human established, never
that the assault was resolved or the person is safe. No outcome mechanically
overrides outstanding applicable emergency, safeguarding, notice/reach or other
human duties. Optional contact refusal or inability to contact is evidence to
assess, not an automatic closure command. If another service assumes an ongoing
duty, disposition requires attributable acceptance and the continuing
responsibility reference; a sent page or forwarded email is insufficient.
`assessment_completed` requires the human's documented determination of what
responsibility remains and who owns it; the phrase alone cannot release a hold.
If required care, contact, escalation or receiving acceptance remains unfulfilled,
the obligation remains open. Mere elapsed time never self-disposes it.

**9. Transfer between cards preserves the object and protection.** A permitted
same-tenant merge moves or links every open obligation to the surviving card in
the same transaction; identity, history, clocks and receiving restrictions
survive. A merge may not de-duplicate distinct duties without a separately
attributable human determination. Refuse an incompatible survivor or missing
authority rather than discard the duty. Historical source-card proof retains the
transfer link. No cross-tenant transfer is created. A merged card's correction
continues through its survivor under the existing correction law.

**10. Guard every terminal at the actual write.** An open support obligation
blocks a terminal commit, including `closed_not_campus`, `closed_unverified`,
`resolved`, and a return to a terminal after correction. A merge is allowed only
with the atomic preservation in clause 9. `resolved_pending_proof` is not a
terminal and may retain the visible hold; neither its presence nor a completed
repair track disposes support. The state model, actual writers and database
enforcement must agree. Updating the pure model alone is insufficient:
`route/apply.py::commit_action` explicitly constructs unobserved axes at defaults.
Use a common card-lock ordering for obligation creation/transfer/disposition and
terminal writers, with transaction-bound invariant enforcement over current
rows. Checking before locking or after replying to the caller is too late.

**11. Truthful proof without a second sensitive narrative store.** Proposed
card-scoped literals are `support.opened`, `support.accepted`,
`support.transfer_offered`, `support.transfer_ended`, `support.transferred`, and
`support.disposition_recorded`. The ended-offer event identifies the offer and
outcome (`declined`, `expired`, `cancelled`, `superseded`) without claiming a
transfer. State and its attributable event stage in the same transaction, with
outbox work derived under its existing send authority; fold/projection failures
remain visible and recoverable. Each event binds obligation/revision, prior
revision, act/decision references, time and the authenticated actor type. Human
acts use `human`; an actual automatic opening or expiry uses `system_job`, not a
fabricated human. Retain the minimum lawful metadata and protected references,
never raw assault narrative, safe-contact instructions or unnecessary sensitive
attributes in immutable payloads. Adding a literal to the closed table does not
prove its consumer or projection exists. Every new literal needs those concrete
consumers and scoped proof tests. The separately parked P0 storage work remains a
dependency for the protected-storage claim; this proposal does not duplicate it.

**12. Access and sends remain separately authorized.** Support protection persists
after assignment outside an implicated chain. Access must be tested at queue,
count, preview, acceptance, transfer, member continuation and proof/export
surfaces, including existence and derived content. Ordinary operator membership
alone grants no support-record read or transfer authority. Approved safe guidance
does not grant the protected record. A new support notice cannot borrow the
emergency standing artifact; R0's actual case-approval rules and existing bounded
exceptions continue. Internal retries do not duplicate duties or human acts;
provider-boundary ambiguity retains the existing approved resend/reconciliation
law and its honest history, not an exactly-once-delivery claim.

## State and event mapping for implementation review

| Action | Required starting condition | Result | Proposed record |
|---|---|---|---|
| Open from a trusted R3 decision | Applicable decision, no obligation for that occurrence | Awaiting acceptance; original clock begins | `support.opened` |
| Personally accept initial duty | Awaiting; current revision; eligible acting human | Accepted; actual holder recorded | `support.accepted` |
| Offer transfer | Accepted duty; current revision; authorized offerer; eligible target | State/holder preserved; one current offer | `support.transfer_offered` |
| End an unsuccessful or superseded offer | Matching current offer; appropriate authority or ratified expiry | Duty persists; offer outcome recorded | `support.transfer_ended` |
| Personally accept transfer | Matching unexpired offer; target eligibility and revision current | Accepted by target; prior holder/history preserved | `support.transferred` |
| Record disposition | Accepted, current revision, clause 8 satisfied | Disposition recorded; no unresolved offer masquerades as pending | `support.disposition_recorded` plus ended-offer record if needed |
| Link/move duty during permitted card merge | All open duties preserved; authorized compatible survivor | Same duty/clock/protection at survivor | Existing `card.merged` with exact obligation-transfer references |

An initial duty with no accepting human cannot jump directly to disposition. A
supervisor who must assess it first accepts personally. Personal acceptance may
record an earlier verified responsibility fact only as an explicitly attributed
human attestation; it may not backdate the platform's receipt/acceptance event or
claim a model personally witnessed it. Displayed responsibility must follow the
actual recorded basis.

## What the coupled R3 amendment still owes

The other half is a typed decision **before disclosure**, applied coherently to
web, SMS and overflow/drain. The adult basis concerns the affected person, not
merely an adult reporter; no age cutoff, identity proof, delay threshold or
demographic inference is invented here. A historical cue belonging to the ruled
past event must not automatically defeat that exception. Present danger,
affirmative emergency requests and retained child/self-harm/overdose/entrapment
rules retain their emergency authority. Unknown or contradictory context is not
an adult exception or proof of safety. The exact contextual predicates, U1
generation bytes, degradation behavior and input facts remain to be completed
and qualified together. This support lifecycle does not authorize suppressing a
lexical trigger on its own.

The proposed U1 `support_need` field in the earlier R3 design remains an
assessment, not a reader grant or a human acceptance. Model absence/refusal and
the ordinary facilities DAG gate cannot erase a duty already established by the
trusted R3 decision. Campus-specific human duties, safe destinations, language
validation and staffed response settings remain the retained activation work.

## Required acceptance and alternatives

The implementation must exercise actual authenticated actors, transaction
failures, competing acceptances and terminal/merge races. Verify that:

1. Duplicates and stale revisions cannot create two acceptances or reset delay.
2. An offered transfer never creates an interval with no recorded duty; a revoked
   holder cannot read or act, and the authorized backup can personally take over.
3. All terminal and reterminalization writers refuse an open duty; a successful
   merge preserves every duty at the survivor under the same protection.
4. A model failure, repair closure, page acknowledgment, emergency handoff or
   optional-contact decline cannot silently dispose support.
5. Staged events fold into verifiable, correctly scoped proof; a rendering or
   export failure cannot hide who accepted, transferred or disposed the duty.
6. Actual permitted send bytes/recipients and truthful receipt/attendance states
   match the chosen R3 policy and R0 authority through recovery and absence.

**First-best:** keep this as a focused support obligation using shared
transaction, clock, authorization and proof infrastructure. It earns a separate
lifecycle because the existing assignment acknowledges repair work and cannot
transfer acknowledged work under its present ruling. The cost is a new object,
its views and end-to-end acceptance work. It avoids conflating support with
repair, and allows both responsibilities to coexist on one report.

**Second-best:** generalize assignment into explicitly typed repair/support
responsibility. This is defensible if a later code-level design demonstrates
less total machinery while preserving both meanings. It requires migration of
all existing writers, clocks, resolve coupling, permissions, projections and
proof vocabulary, plus an explicit support-only accepted-transfer rule. Merely
adding a `kind` column leaves the current side effects intact. Existing immutable
assignment events cannot be retroactively relabeled. A measured simpler design
with equivalent invariants would change this recommendation; reuse by name alone
does not.

An untyped generic task or a renamed emergency hold is not a credible equivalent:
neither establishes protected personal responsibility and its release condition.
No new framework is proposed for other hypothetical domains.

## Review correction — a new duty after a completed terminal

**This addition completes clauses 2 and 10; it is not an exception allowing a
terminal writer to ignore an already open duty.** The initial draft specified
that writer order but omitted the opposite order: a legal terminal commits, then
a trusted genuinely new support duty arrives. Retaining that omission would
force an implementer to choose between a dropped need, an unauthorized reopen,
and an apparently finished card carrying hidden live responsibility.

Retain the new duty as an independent protected obligation linked to the
historical card, with `post_terminal_basis_ref` naming the terminal event that
preceded it. Its `support.opened` transaction also makes an owned protected
follow-up/review entry actionable, using the same acceptance, protected backup
and waiting-clock contract above. It must not wait for permission to rewrite the
historical card before the authorized support human can receive and act on the
new duty. It does not invent a second reporter submission, run a new facilities
repair path, or automatically reopen the old card.

Under the shared card lock, distinguish the two committed orders: obligation
first means terminalization refuses (unless a permitted merge preserves it);
terminal first means the new obligation records that historical terminal basis
and the protected follow-up. This second order permits an open independently
actionable obligation linked to an already terminal base. It is an explicit
refinement of the proposed database invariant, not permission for a later
terminal transition, including reterminalization, to ignore open support. The
database/model must validate that basis and follow-up coupling; a client cannot
select this mode to bypass the first-order guard. A retry of an old disposed
decision is still a duplicate, not a genuinely new duty.

The old resolution remains an **as-of** historical fact. Current member,
operator, task and proof projections must disclose the linked open responsibility
to their authorized readers and must not present the combined matter as finally
handled. Support acceptance, transfer, escalation and disposition must remain
usable while that base is terminal; reusing the repair assignment's blanket
terminal refusal would strand this path. Support-disposition alone never edits
the prior terminal verdict or its historical proof.

Protected human review distinguishes a genuinely new need from evidence of harm
or a material error in the earlier handling. Where the existing correction law
applies, the original card (or a merged card's survivor) must enter its authorized
`reopened_for_correction` process with the required correction reach and proof.
The linked follow-up does not substitute for that correction or postpone an
already applicable emergency duty. Follow merge links before choosing the current
card: an active survivor receives ordinary open support; an already terminal
survivor uses this post-terminal path. Every link/read remains under the same
support protection, and a missing/inaccessible survivor is an owned failure,
never permission to disclose or drop the signal.

Add both ordered race outcomes and late post-terminal arrival to the actual
database/worker/UI/proof acceptance set. Exercise the authorized human's complete
follow-up while the base remains terminal, and correction when prior harm/error
is established. This addition is a design requirement, not a reproduced database
race or an implemented continuation.

**Other pre-review correction:** the first draft allowed a transfer offer for an
unspecified open duty. Before the reviewed version, clause 5 and its table row
were restricted to an **accepted** duty. Initial eligible primary/backup humans
accept an awaiting duty personally; the first acceptance is not called a transfer.

**Review-binding and role precision:** eligibility is specific to this duty and
the proposed act. Being a shield officer, generic supervisor or permitted record
reader does not itself authorize support acceptance, transfer or disposition.
The reviewed context binds the current card link, obligation revision, receiving
scope, offered target and relevant authority/configuration versions. Relinking
the card or changing approval-significant routing/receiving scope invalidates the
old review; the committing act must revalidate the complete binding. This may use
the current configuration version rather than a write to every affected object,
but no stale packet may commit merely because its obligation revision still
matches. Incompatible offers end explicitly and require a fresh reviewed offer;
a merge cannot silently carry an old offer into a different receiving scope.

**Explicit stop:** only this candidate and its bounded evidence/reviews are
authored under `exchange/`. No schema, product, safeguard, canon or parked package
is changed; no runtime service, provider call, landing or activation is started.
The full R3 reserved act is not yet ready for enactment, and the platform goal
remains incomplete. Continue the remaining independent preparation while the
nine already delivered decision requests await actual answers.
