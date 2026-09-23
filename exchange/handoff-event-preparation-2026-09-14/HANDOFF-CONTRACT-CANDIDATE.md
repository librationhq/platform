# R3 — Guidance, contact and confirmed handoff

14 September 2026. **T0, off-cliff, report-only preparation. Unratified candidate.**
This is the event/consumer half of the existing R3 preparation. It complements
the entry contract and protected-support obligation; it does not replace either,
enact an amendment, grant an outward-call capability or advance a parked package.
The nine existing decision requests retain their status.

## Evidence and governing distinction

The current `api/app.py::deflection_rendered` records a surface callback as both
`redirect.deflection_sealed` and `redirect.contact_attempted`, advancing the card
from engaged to contact_attempted. Its comments explicitly describe this as
M5a's narrowed render-as-attempt implementation. `triage/release.py::confirm_handoff`
requires that latter state before a named operator can confirm the handoff.
`statespec/model.py` also maps engagement and reengagement to deflection sealing.
Those are existing meanings, not evidence that a safety-desk send took place.

The adjacent instrument executes those two unchanged function bodies against
scripted SQL. Its nine scenarios establish the selected branches: confirmation
from engaged refuses; rendering stages the two events; repeat rendering dedups;
confirmation after the advance succeeds; and a synthetic second engagement with
an old deflection seal gets no fresh deflection seal. The latter initial state is
a fixture, not an implemented reengagement performer. The render/contact payloads
contain surface, report reference and actor, without a standing artifact,
destination, outbound content or channel receipt reference.

These are not browser, API, authorization, database, concurrency, service, proof
fold or clinical tests. The output-model substitute does not apply real API
serialization defaults. A deliberately fictional reason passing the helper says
nothing about an unauthenticated caller or the truth of a real human's account.

The dated governing evidence is explicit: `fix_plan.md:20170–20174` records
the founder's 27 August ruling ④ directing the render-based advance, and
`fix_plan.md:20463–20474` records its retry/clock and per-engagement debts. This
candidate requires an explicit prospective amendment of that narrowed performer;
it does not characterize the prior authorized implementation as an unruled act.
The full destination remains ARCHITECTURE §5.8: immediate manual guidance,
standing-approved emergency-handoff dispatch, a named human's confirmation,
retries/escalation and a named waiting clock, with a human relay in shadow.
§5.1a separately requires emergency guidance/attention under provider refusal or
model outage. That does not itself authorize a new disclosure. The selected
historical-support exception must be decided before disclosure, and the immediate
standing handoff remains intact wherever its independent grounds apply.

The amendment therefore changes the **new generation's** event interpretation
and performers explicitly. It must not relabel historical M5a events as provider
attempts or fabricate an old approval artifact. A browser failure must neither
authorize a dispatch nor prevent an evidenced manual handoff from being recorded.

## Candidate contract

**1. Give each owed handoff a durable identity.** A new emergency engagement has
an opaque `engagement_id`, tenant, original receipt/report reference, original
and current card links, trusted entry/reassessment decision reference, applicable
ground references, policy generation, original opened time and monotone revision.
Its semantic version is explicit. Duplicate processing of the same decision
attaches to that engagement without restarting its clock. New evidence during an
open engagement is appended and reassessed; material new danger after a confirmed
handoff opens a new engagement rather than reusing the old confirmation.

The engagement can exist from durable receipt, before a card is admitted. Its
protected waiting work must be visible to the authorized emergency operator.
Card admission attaches the same identity atomically, without another handoff or
reset clock. Pre-card evidence needs its own tenant/receipt-scoped envelope and
later chain linkage; the current card-required event table does not implement
this merely because a candidate names it. No fictitious card event is inserted.

**2. Separate the four authorities at execution.** The trusted entry decision
supplies emergency grounds; the current standing approval supplies automated
dispatch authority; scoped operator authority supplies human confirmation; and
the support contract supplies its distinct protected duty. None substitutes for
another. A generic operator login, report reference, queue rank, model claim,
guidance callback or support assignment cannot mint any of the other authorities.
The renderer does not start or cancel emergency dispatch. The dispatch consumer
runs even if the member disconnects, within its already approved scope.

**3. Use the following proof vocabulary for the new generation.** These are exact
candidate literals and required relationships, not already installed schema.
Every event has schema/generation, tenant, causal/operation identity, recorded
time, actor provenance and bounded typed references. An optional reported
occurrence time retains its source and does not replace the server's record time.
Payloads omit raw narratives and endpoints; authorized protected artifacts retain
the necessary evidence. Unavailable evidence is represented as unavailable.

| Literal | Fact and required binding | Consumer consequence |
|---|---|---|
| `redirect.engaged` (new) | The trusted decision opened a particular engagement; decision, ground and original receipt references | Open the emergency hold and owned waiting work. It does not prove a screen or contact. Engagement/reengagement refinement maps here. |
| `redirect.deflection_sealed` (existing literal, explicit new-generation shape) | A specific emergency/manual-help artifact/version and exact rendered variant were `response_returned` by an adapter or `surface_render_attested` by the bound client; receipt/input version, purpose, channel and source of observation | Guidance history only. Returned SMS is not carrier delivery; a client render attestation is not independently witnessed comprehension. This guidance evidence requires no live emergency overlay and may record the refusal/breaker floor independently. |
| `redirect.attempt_prepared` (new) | Durable intent for a particular engagement/attempt, exact approved template and typed-slot artifact, ratified destination/ladder position, standing approval ID/version, authority epoch and operation/idempotency identity | Work eligible for the dispatch gate. This is neither a sent message nor a contact attempt; it cannot advance the overlay. |
| `redirect.contact_attempted` (existing literal, explicit new-generation shape) | Observed actual adapter/contact attempt or an attributed human account of actual manual contact, with engagement/attempt, channel, artifact/destination references and evidence basis. Automated attempts bind the standing approval actually checked; manual attempts bind their configured manual/relay protocol and actual actor | Establish contact-attempt evidence. Transport acceptance and successful handoff remain separate. A mere queue insertion, claim or guidance callback cannot emit this fact. |
| `redirect.attempt_observed` (new) | A later typed observation for the same attempt: `gateway_accepted`, `definite_failure`, `outcome_unknown`, `reconciled_accepted`, or `reconciled_not_sent`, with source/receipt reference and observed time | Update truthful attempt status and retry/reconciliation work. No observation automatically becomes human handoff confirmation. Preserve conflicting receipts and escalate them; do not silently overwrite one. |
| `redirect.handoff_confirmed` (existing literal, new-generation shape) | Named authenticated, currently authorized human personally attests this engagement reached the emergency channel: confirming actor, actual attempt/manual-contact reference, protected reason/evidence reference, receiving context, reviewed engagement revision and idempotent act identity | Release this engagement's emergency hold. It does not close another engagement, a support duty, a notice, an escalation or the facilities card. |
| `redirect.escalated` (new) | A due wait, missing/revoked authority, definite failure, ambiguity or exhausted ladder created/advanced a named emergency task: engagement, original clock, policy version, reason class, task and configured next-contact references | Make responsibility visible and actionable; permitted next dispatches still pass current authority. Resolving a page/task does not confirm handoff. |
| `redirect.duty_reclassified` (additional migration-only proposal, separately unratified) | The scoped named-human act and complete legacy/current decision, support and review binding required by clause 10a | Only if that permission is expressly adopted, resolve this qualifying legacy emergency duty as reclassified. It is not a handoff confirmation, a generic cancellation, or resolution of its continuing support/recovery duties. |

Retain the existing deflection literal for actual report-specific emergency
guidance; a new generic guidance namespace is unnecessary for this amendment.
Generation and observation kind keep new facts distinguishable from historical
M5a payloads. Dedup a repeated observation by receipt, artifact variant and
observation kind; a second engagement or changed artifact must not be suppressed
by an old per-card seal. Do not duplicate the same observation as another event
merely to supply an engagement's causal proof: reference the actual prior fact
where appropriate. Exact member-facing instructions remain a governed
artifact, with their appropriate approved language/variant. An artifact commitment
must refer to the actual content and available evidence; a bare unprotected hash
of sensitive low-entropy slots is not a privacy mechanism. The separately parked
storage cure remains a dependency, not authority to create another narrative store.
Pre-submission static help and navigation do not fabricate a report/receipt or a
report-specific event. A submitted report's render callback requires an
unforgeable, scoped operation binding to the receipt, actual artifact/variant and
permitted observation; guessed IDs cannot attest another report's guidance. This
binding authorizes only that observation and does not authenticate a clinical
fact, prove independent rendering/comprehension, or authorize dispatch.

**4. Keep wire authority current and outcomes honest.** The emergency dispatcher
uses a distinct typed emergency-handoff capability. Reuse verified transport and
receipt plumbing where suitable, without disguising an emergency send as an
ordinary case approval or widening an addition-policy token. Its legal destination
set and content are the current ratified standing artifact, with the three locks
and explicit expiry/revocation. Template/destination changes create a new artifact
and invalidate old prepared work as prescribed by §5.8. No new autonomous 911 call
or vendor-API adoption follows from this candidate.

Preparation and the final pre-wire gate bind the exact bytes/typed-slot rendering,
destination, current engagement, policy and authority revision. Every participant
that can revoke or change those facts must share an enforceable ordering boundary
with dispatch. A revocation ordered before that boundary prevents the old send;
one ordered after an external call begins cannot unsend it. Record the ordering
and actual outcome without claiming retroactive cancellation. A transaction merely
reading an approval twice does not establish this guarantee. The actual mechanism
must be reviewed and tested against the real runtime roles and worker races.

`attempt_prepared` is durable before a potentially irreversible call. If a crash
leaves it uncertain whether that call happened, record/recover `outcome_unknown`;
do not fabricate `contact_attempted`, acceptance or a negative send count. Emit
contact-attempt evidence only where the adapter or human has a sufficient factual
basis. Provider rejection before contact and unknown network outcomes retain their
distinct facts. Provider acceptance is not desk receipt, and desk receipt is not
the named human confirmation that releases the hold.

Reconcile using the original idempotency identity and actual provider receipts
where supported. A retry is a deliberate new or deduplicated attempt under the
configured emergency policy, with its relationship to the predecessor recorded.
Never claim exactly-once delivery across an uncertain external boundary.
Preserve the existing duplicates-over-drops law: ARCHITECTURE §8.2 explicitly
applies §5.6's bounded reconciliation and resend requirement at the provider hop.
At the applicable reconciliation window's expiry, unresolved ambiguity requires
the governed resend/failover, even if the evidence source is down, followed by
bounded retries and the operator task. Reuse `delivery.resent_on_ambiguity` with
the typed emergency engagement/attempt subject and real consumers; do not invent
an ordinary notice to make the evidence fit. The resend must still pass current
authority, shadow and kill controls. A refused automated leg retains the immediate
manual/owned escalation duty rather than granting a forbidden send.

Human emergency escalation and manual help run alongside reconciliation and must
not wait silently on a provider query. An indefinitely visible unknown state is
not an adequate recovery. This preserves an existing policy, not a new question
about whether duplicates are preferable to drops. Its actual ratified settings
and the emergency cadence/ladder must be applied together; copying an ordinary
waiting-card delay or inventing a new value does not qualify that integration.

**5. Permit real manual confirmation without a successful browser.** A named
eligible operator may record actual manual contact and confirm it through the
configured manual/human-relay protocol even while the machine is still engaged
or an automated outcome is unknown. The act records what that operator attests,
not an assertion that the receiver personally logged in or that a model verified
it. A quoted or relayed report retains who supplied it; nobody wears the absent
receiver's identity. An automated standing-artifact reference is required only
for an automated act; missing automated authority cannot make the manual floor
unrecordable.

Where no contact-attempt record exists, this single reviewed human act atomically
records the actual manual contact and the confirmation, in causal order. It does
not forge a preceding rendered screen. It maintains the meaningful
engaged → actual contact attempt → handoff confirmed sequence while eliminating
the browser as its prerequisite. It requires an attributable basis for the
handoff, not merely acknowledgment of a task or agreement to look later.

The exact current engagement and review revision are mandatory. The authority
check includes tenant, the protected record scope and the right to perform this
emergency act. Reason/evidence handling obeys minimization and scoped access.
Duplicate submission with the same operation and content returns the recorded
result; changed content under the same operation refuses. Confirmation of an old
engagement cannot release a new one. Remaining dispatch work is cancelled where
still cancellable under the same ordering boundary; an already started call and
later receipts remain recorded honestly, never erased.

**6. Preserve all holds through retries, merge and late evidence.** An emergency
hold remains while any attached engagement is unresolved, including when no
attempt could be authorized, a provider failed, the browser disappeared or the
ladder was exhausted. Actual human handoff confirmation resolves it; the separately
proposed, migration-only disposition in clause 10a would be another resolution
only if expressly ratified. There is no generic cancellation or model downgrade.
A merged survivor inherits each unresolved engagement and
the oldest waiting age. The merge records original/current links, destinations,
pending attempt identities and scoped access; it neither creates an extra send
nor cancels a predecessor's live attempt. One confirmation discharges only the
engagement it identifies. Shared recipients do not erase independent duties.

If a new applicable emergency decision arrives after a lawful terminal, create
the emergency engagement and immediately actionable protected follow-through
linked to that historical card/receipt. Do not reject a real new duty merely to
preserve a final-looking card, or manufacture a facilities report on the person's
behalf. Preserve the old terminal evidence; withhold any current composite claim
that nothing remains owed. Apply the existing correction/reopening obligation
where harm or material error requires it. This uses the same explicit late-duty
ordering discipline as the reviewed support obligation; actual terminal writes,
merge, proof-finalization and reader paths must enforce it together.

**7. Give waiting an actual owner and running clock.** Open emergency work names
the configured responsible role/seat and escalation path without falsely claiming
a particular person has accepted it. The consumer, scheduler, operator view and
page path all use the original engagement/receipt time, including overflow,
worker recovery, transfer and shadow relay. A genuinely new engagement starts
from when its new duty first arose or was received, retaining that event's
attributed time; it does not inherit an invented wait before the duty existed.
Each distinct engagement has its own clock. Duplicate recognition, retries,
admission or migration cannot give an existing duty a younger clock. Dedup repeated scheduler ticks by
engagement and policy step. Retain overdue history when policies change.

Use the ratified emergency cadence, next-contact ladder, failure/exhaustion and
handoff-unconfirmed page rules. If actual values or staffing are missing, record
the missing configuration, preserve manual guidance and expose actionable operator
work. Do not borrow the ordinary four-hour waiting-card clock, silently use the
fictional presence 10/15-minute placeholders, or call an unset deadline qualified.
Real staffed settings and privileged activation remain founder/campus acts.

**8. Shadow and kill/revocation modes retain the human floor.** Shadow structurally
prevents every automated dispatch, including this class, while producing the
existing `delivery.suppressed_shadow` evidence through a versioned, typed
emergency-handoff subject/engagement variant and its actual consumers, alongside
an immediate human-relay task. Include an attempt reference only if that attempt
actually exists; never invent an ordinary notice or case approval to satisfy a
legacy payload shape. The operator
records the actual relay/contact and confirmation with the same engagement and
clock. Missing/revoked standing authority or an applicable kill switch prevents
the automated leg and invokes the configured manual path and operator page; it
does not transform generic support guidance into emergency authority. No shadow,
live send, new infrastructure or real-data crossing is authorized by this text.
In shadow, internal operator alerts must not quietly become automated outward
pages under another name; outward relay remains the human's act within the
configured zero-machine-send protocol.

**9. Projections report evidence and retain privacy.** Member guidance distinguishes
receipt of a report, availability of emergency help and any actually established
responsibility/contact state. It does not promise delivery, attendance or safety
from a queued attempt or browser event. Operator views show each active engagement,
current owner/coverage, original due clock, attempted/unknown/confirmed facts and
the next permitted act, including manual confirmation independent of browser
state. Scoped verifiers can connect the approved artifact, typed content,
destination, attempts, receipts, confirming human and later corrections.

Public/forwardable guidance exposes only safe approved guidance and its lifecycle;
it does not expose private report text, identities, reasons, endpoints or internal
case details. Receiving the initial life-safety handoff does not grant continuing
access; shield protection reasserts afterward, including the implicated-desk case.
Rendering the same fact on a general console is not automatically permitted.
New literal/payload validators, fold actor checks, redaction/export projections,
retention and read-audit paths must be adopted together. This packet does not
claim current storage or proof exports satisfy them.
The validators distinguish system-observed automated contact from a human's
manual-contact attestation. A missing or invented human actor cannot fold as a
default system job, and a provider receipt can never mint a human confirmation.
The new generation's required IDs, causal references and authority discriminators
have no silent legacy defaults.

**10. Cut over all writers and readers coherently.** Preserve M5a history under
its recorded generation: a historical `redirect.contact_attempted` caused by a
render remains a guidance attempt, not an automated safety-desk call. No backfill
creates a provider receipt, standing artifact, human confirmation or original
timestamp. New-generation engagement IDs and payload versions are required by
all new producers/consumers; a legacy writer cannot process new work or downgrade
its shape. Historical unconfirmed holds require explicit reconciliation and an
actionable current representation. Retain every still-applicable emergency duty;
do not assert that every historical hold remains an applicable emergency after
the adopted policy changes. Clause 10a addresses the narrow legacy-policy case,
and remains a reserved choice. Do not blindly replay
them as first automated sends: establish prior contact/current need through the
recorded reconciliation/manual path. An existing human confirmation retains its
historical meaning; it does not confirm a later engagement.

**10a. A migration-only release is a new, explicit reserved decision.** The review
identified this case: an old M5a hold was opened on an adult's past assault, but
the adopted current entry rule establishes that its relied-on cue belongs only
to that qualifying past event and no emergency ground remains. The selected route
is now protected urgent support. Leaving the old hold indefinitely, fabricating a
handoff confirmation, or sending merely to clear it would each fail a different
part of the intended contract. The founder selected the new routing direction;
he has not separately ratified authority to retire this historical emergency hold.

**Proposed first-best disposition:** admit the additional candidate literal
`redirect.duty_reclassified` and a scoped named-human act confined to that legacy
case. It binds the legacy engagement/record generation, adopted policy version,
fresh trusted entry decision, exact affected-person/event and excluded-cue basis,
reviewed input/engagement revision, authentic acting human and protected reason.
All current and historical emergency grounds must be accounted for: missing,
unknown, conflicting or unlinked grounds cannot satisfy this act. The operator's
choice or a model's negative answer alone cannot supply eligibility. A still
applicable affirmative request, current/possible danger or independent ground
prevents this disposition.

The same transaction records the prospective reclassification and opens or links
the continuing protected support obligation, its configured receiving scope,
original waiting basis and actionable escalation. Required support review and
acceptance remain actual named acts, never inferred from that link. Support and
other outstanding obligations still block premature composite finality. Lock the
actual engagement/input/authority revision against concurrent new evidence,
confirmation, merge and dispatch. A newly applicable emergency after this act
creates its own engagement; it cannot be lost behind the retired legacy one.

The event states only that the historical duty has been prospectively reclassified
under the adopted rule. It does not mean a handoff occurred, that an earlier act
was wrong, that the person is safe, or that support ended. Preserve all earlier
contact evidence and unknown outcomes. Stop remaining attempts where cancellable,
reconcile any in-flight or late provider result, and keep actual failure/recovery
work visible. Do not erase those attempts or undo an external contact by changing
a status. Any existing harm/material-error correction duty survives. This is not
a general power to cancel new-generation emergencies, and its actor/payload,
hold, proof and projection guards require the same reserved amendment.

This recommendation gives a truthful finite migration path while keeping each
release personally accountable and tied to an adopted narrow rule. Its cost is
an additional controlled resolution and review of each affected legacy case.
The original evidence is durable; the decision can be corrected prospectively,
but missed response time or a disclosure cannot be undone. New evidence showing
the eligibility predicate or receiving workflow unsafe would change the
recommendation and require correction, not a quiet widening.

**Second-best interim:** leave these specific legacy cases for explicit founder
disposition individually while independent work continues. Keep them visible,
preserve protected support and all actual emergency duties, and do not send or
claim confirmation solely to clear migration. This reserves more direct control
but creates a founder bottleneck and is not a complete autonomous migration
mechanism. It is not credible as the long-term default. Until the first course
or another lawful exact disposition is ratified, this case is visibly unresolved;
the packet does not claim a complete migration or presume that release permission.

The coupled amendment changes the architecture's named event/transition mapping,
closed vocabulary and payload/actor guards, concrete DB integrity constraints,
entry/queue/drain/U1/dependency consumers, handoff capability and transport gate,
clock/worker/page path, confirmation API and accessible review flow, holdings and
proof readers, old-generation replay, and tests that currently equate render with
contact. Ordinary acceptance tests must exercise the real implementations, not
mint the required state before the act under test. These changes remain reserved
where they change safeguards/sealed contracts; the present file is not authority
to edit them.

## Acceptance and recommendation

The complete implementation must demonstrate both sides: applicable authorized
handoffs actually execute within their configured clock, and unrelated or
unapproved disclosures cannot execute. Required scenarios include independent
web/SMS guidance and handoff; disconnect before render; actual manual/shadow relay;
refusal/model outage on a support-only report; missing or revoked approval; changed
template/destination; forged callback, actor or cross-tenant engagement; duplicate
confirmations and stale revisions; two engagements on one card; overflow/drain;
worker deaths before/after wire and acknowledgment; receipt conflicts; merge,
late danger after terminal and recovery; escalation/ladder exhaustion; and shield
reassertion. Verify current runtime roles, durable database outcomes, actual
artifact/recipient bytes and receipt ceilings, proof fold/export scope, operator
accessibility and staffed protocol rehearsals. Scripted probe results qualify
none of those integrations. Clinical/language/destination validation and provider
sandbox qualification remain required before corresponding claims or real use.

**First-best:** implement the complete versioned engagement, honest guidance and
attempt evidence, governed dispatch and independent human confirmation together.
This directly fulfills the committed §5.8 destination and the selected privacy
boundary; its cost is a coherent migration across real consumers and operational
qualification. Reuse transport and shared ordering primitives where their actual
semantics fit, and preserve the emergency capability as its own governed class.

**Second-best operating mode:** use the same honest engagement/clock/proof model
with a staffed manual/human-relay channel while an automated leg is unqualified.
That is necessary for shadow and degraded operation, and may qualify a constrained
deployment with explicit activation approval. It does not establish completion of
the committed automated handoff capability. Keeping render-as-contact in new work
is not a credible alternative: it cannot prove delivery or support a manual
handoff independent of browser success.

**Explicit stop:** candidate preparation only. Exact input/prompt-generation
integration and the full reserved R3 enactment remain unfinished. No new founder
question is delivered by this file. Nine existing requests remain pending; no
implementation, landing, activation or parked-package action has occurred here.
